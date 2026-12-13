#!/usr/bin/env python3
"""Score text files with the GPTZero API. Standard library only.

This sends the text to GPTZero, an external service. Do not send unpublished work
unless you accept GPTZero's data policy. GPTZero API access is sold separately from
the web app; set your key first:

  export GPTZERO_API_KEY=...
  python3 scripts/gptzero_check.py eval/samples/*.md eval/outputs/ours-rebuild/*.md
  python3 scripts/gptzero_check.py --dry-run draft.md        # show what would be sent

Each response is saved as JSON under --raw-dir, and one row per file is appended to
--csv (default eval/results/gptzero.csv), which eval/report.py summarizes. The row's
"condition" is the name of the file's parent folder (samples, ours-rebuild, ...).

The response format may change; fields that are missing are left blank, and the raw
JSON is always kept.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

API_URL = "https://api.gptzero.me/v2/predict/text"
FIELDS = ["date", "condition", "sample", "run", "predicted_class", "ai", "mixed", "human", "ai_paraphrased",
          "confidence", "words", "source", "notes"]


def first(d, *keys):
    for k in keys:
        if isinstance(d, dict) and d.get(k) is not None:
            return d[k]
    return None


def summarize(resp):
    doc = resp
    if isinstance(resp, dict) and isinstance(resp.get("documents"), list) and resp["documents"]:
        doc = resp["documents"][0]
    probs = first(doc, "class_probabilities") or {}
    sub = first(doc, "subclass", "subclass_probabilities") or {}
    ai_para = None
    if isinstance(sub, dict):
        for k, v in sub.items():
            if "paraphras" in k.lower():
                ai_para = v if not isinstance(v, dict) else first(v, "probability", "prob")
    return {
        "predicted_class": first(doc, "predicted_class", "document_classification"),
        "ai": probs.get("ai", first(doc, "completely_generated_prob")),
        "mixed": probs.get("mixed"),
        "human": probs.get("human"),
        "ai_paraphrased": ai_para,
        "confidence": first(doc, "confidence_category", "confidence_score"),
    }


def call(text, key, timeout=60):
    body = json.dumps({"document": text, "multilingual": False}).encode("utf-8")
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "x-api-key": key, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score text files with the GPTZero API.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--csv", default="eval/results/gptzero.csv")
    ap.add_argument("--raw-dir", default="eval/results/gptzero-raw")
    ap.add_argument("--run", default="1", help="run label, for repeated scans of the same file")
    ap.add_argument("--sleep", type=float, default=2.0, help="seconds between requests")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    key = os.environ.get("GPTZERO_API_KEY")
    if not key and not args.dry_run:
        print("Set GPTZERO_API_KEY first (or use --dry-run).", file=sys.stderr)
        return 2

    if not args.dry_run:
        os.makedirs(args.raw_dir, exist_ok=True)
        os.makedirs(os.path.dirname(args.csv) or ".", exist_ok=True)
        new_file = not os.path.exists(args.csv)
        out = open(args.csv, "a", newline="", encoding="utf-8")
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()

    for i, path in enumerate(args.files):
        text = open(path, encoding="utf-8").read().strip()
        words = len(text.split())
        condition = os.path.basename(os.path.dirname(os.path.abspath(path)))
        sample = os.path.splitext(os.path.basename(path))[0]
        if words < 250:
            print("note: %s has %d words; results under about 250 words are unstable" % (path, words), file=sys.stderr)
        if args.dry_run:
            print("would send %-40s %5d words  condition=%s" % (path, words, condition))
            continue
        try:
            resp = call(text, key)
        except urllib.error.HTTPError as e:
            print("error %s on %s: %s" % (e.code, path, e.read().decode("utf-8", "replace")[:300]), file=sys.stderr)
            continue
        except urllib.error.URLError as e:
            print("network error on %s: %s" % (path, e), file=sys.stderr)
            continue
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        with open(os.path.join(args.raw_dir, "%s__%s__run%s__%s.json" % (condition, sample, args.run, stamp)), "w") as fh:
            json.dump(resp, fh, indent=1)
        row = {"date": dt.date.today().isoformat(), "condition": condition, "sample": sample, "run": args.run,
               "words": words, "source": "api", "notes": ""}
        row.update(summarize(resp))
        writer.writerow(row)
        out.flush()
        print("%-28s %-34s class=%-8s ai=%s mixed=%s human=%s" % (
            condition, sample, row["predicted_class"], row["ai"], row["mixed"], row["human"]))
        if i + 1 < len(args.files):
            time.sleep(args.sleep)
    if not args.dry_run:
        out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
