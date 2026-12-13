#!/usr/bin/env python3
"""Free, offline proxies for AI detectors, for development only. Not GPTZero.

Two detectors:
  * desklib/ai-text-detector-v1.01: DeBERTa-v3-large classifier trained on RAID; column "ai" is P(AI).
  * Binoculars (Hans et al., ICML 2024) with Qwen2.5-1.5B as observer and Qwen2.5-1.5B-Instruct as
    performer; column "binoculars", lower means more AI-like. Human abstracts scored about 0.92 to 1.14
    with this pair, AI samples about 0.90 to 1.02, so it separates far less well than desklib.

Setup (about 7 GB of weights, downloaded on first run):
  python3 -m venv .venv-det && .venv-det/bin/pip install torch transformers safetensors sentencepiece protobuf
  .venv-det/bin/python eval/local_detectors.py eval/samples eval/outputs/* --csv eval/results/local.csv
  python3 eval/report.py eval/results/local.csv

Set AH_MODELS_DIR to a folder with subfolders desklib/, qwen-base/, and qwen-instruct/ to load local copies.
"""
import argparse
import csv
import datetime as dt
import os
import sys

import torch
import torch.nn as nn
from transformers import AutoConfig, AutoModel, AutoModelForCausalLM, AutoTokenizer, PreTrainedModel

DEVICE = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
LOCAL = os.environ.get("AH_MODELS_DIR")
IDS = {"desklib": "desklib/ai-text-detector-v1.01", "qwen-base": "Qwen/Qwen2.5-1.5B",
       "qwen-instruct": "Qwen/Qwen2.5-1.5B-Instruct"}


def where(name):
    if LOCAL and os.path.isdir(os.path.join(LOCAL, name)):
        return os.path.join(LOCAL, name)
    return IDS[name]


class DesklibAIDetectionModel(PreTrainedModel):
    config_class = AutoConfig

    def __init__(self, config):
        super().__init__(config)
        self.model = AutoModel.from_config(config)
        self.classifier = nn.Linear(config.hidden_size, 1)
        self.post_init()

    def forward(self, input_ids, attention_mask=None):
        out = self.model(input_ids, attention_mask=attention_mask)[0]
        mask = attention_mask.unsqueeze(-1).expand(out.size()).float()
        pooled = (out * mask).sum(1) / mask.sum(1).clamp(min=1e-9)
        return self.classifier(pooled)


class Desklib:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(where("desklib"))
        self.model = DesklibAIDetectionModel.from_pretrained(where("desklib")).to(DEVICE).eval()

    @torch.no_grad()
    def score(self, text):
        enc = self.tok(text, padding="max_length", truncation=True, max_length=768, return_tensors="pt")
        logit = self.model(enc["input_ids"].to(DEVICE), enc["attention_mask"].to(DEVICE))
        return float(torch.sigmoid(logit).item())


class Binoculars:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(where("qwen-base"))
        dtype = torch.float16 if DEVICE in ("mps", "cuda") else torch.float32
        self.observer = AutoModelForCausalLM.from_pretrained(where("qwen-base"), dtype=dtype).to(DEVICE).eval()
        self.performer = AutoModelForCausalLM.from_pretrained(where("qwen-instruct"), dtype=dtype).to(DEVICE).eval()

    @torch.no_grad()
    def score(self, text, max_tokens=512):
        enc = self.tok(text, return_tensors="pt", truncation=True, max_length=max_tokens).to(DEVICE)
        o = self.observer(**enc).logits[0, :-1].float()
        p = self.performer(**enc).logits[0, :-1].float()
        log_ppl = nn.functional.cross_entropy(p, enc["input_ids"][0, 1:], reduction="mean")
        x_ppl = -(torch.softmax(o, -1) * torch.log_softmax(p, -1)).sum(-1).mean()
        return float(log_ppl / x_ppl), float(log_ppl)


def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += [os.path.join(p, n) for n in sorted(os.listdir(p)) if n.endswith((".md", ".txt")) and not n.startswith("_")]
        elif os.path.isfile(p):
            files.append(p)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--csv", default="eval/results/local.csv")
    ap.add_argument("--no-binoculars", action="store_true")
    args = ap.parse_args(argv)
    files = collect(args.paths)
    desk = Desklib()
    bino = None if args.no_binoculars else Binoculars()
    os.makedirs(os.path.dirname(args.csv) or ".", exist_ok=True)
    fields = ["date", "condition", "sample", "run", "predicted_class", "ai", "binoculars", "log_ppl", "words", "source"]
    with open(args.csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for f in files:
            text = open(f, encoding="utf-8").read().strip()
            d = desk.score(text)
            b, lp = bino.score(text) if bino else (None, None)
            row = {"date": dt.date.today().isoformat(), "condition": os.path.basename(os.path.dirname(os.path.abspath(f))),
                   "sample": os.path.splitext(os.path.basename(f))[0], "run": 1,
                   "predicted_class": "ai" if d >= 0.5 else "human", "ai": round(d, 4),
                   "binoculars": None if b is None else round(b, 4), "log_ppl": None if lp is None else round(lp, 3),
                   "words": len(text.split()), "source": "desklib+binoculars"}
            w.writerow(row)
            print("%-34s %-30s ai=%.3f bino=%s" % (row["condition"], row["sample"], d, row["binoculars"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
