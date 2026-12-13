#!/usr/bin/env python3
"""Run own-writing conditions through a model API instead of a chat web page. Standard library only.

A fallback for when a browser agent cannot use the Gemini or ChatGPT web app. The messages are the same as in
the web tasks; each text gets its own request with no earlier context. Results are stored under their own
condition names (own-gemini-api-*, own-openai-api-*), because an API call is not the same as a chat app, which
adds its own system prompt.

  export GEMINI_API_KEY=...        # or OPENAI_API_KEY=... (never paste a key into a chat or a file)
  python3 eval/own-writing/run_api.py --provider gemini --list-models
  python3 eval/own-writing/run_api.py --provider gemini --model MODEL_ID --condition proofread
  python3 eval/own-writing/run_api.py --provider openai --model MODEL_ID --condition polish --samples h01-h08

Conditions (the draft follows the message after a blank line):
  proofread      the skill's chat-app block, then "Use proofread mode. I wrote this abstract myself; English is not my first language."
  polish         "Polish the English of this abstract."
  grammar        "Fix the grammar mistakes in this abstract. Do not change anything else."
  auto-polish    the block, then "Polish the English of this abstract." (the polish request, with the skill)
  auto           the block, then "Can you improve the English of this abstract? I wrote it myself."
  skill-polish   the block, then "Use polish mode. I wrote this abstract myself; English is not my first language."
The block is the text inside the ```text fence of prompts/chatgpt-instructions.md, or of --block FILE (an A/B
variant). Each reply is saved under replies/<condition>/ and its corrected abstract under outputs/<condition>/
(cut out with extract.py). Existing files are skipped unless --force is given.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from extract import extract_abstract  # noqa: E402
from score import parse_samples  # noqa: E402

MESSAGES = {
    "proofread": (True, "Use proofread mode. I wrote this abstract myself; English is not my first language."),
    "polish": (False, "Polish the English of this abstract."),
    "grammar": (False, "Fix the grammar mistakes in this abstract. Do not change anything else."),
    "auto-polish": (True, "Polish the English of this abstract."),
    "auto": (True, "Can you improve the English of this abstract? I wrote it myself."),
    "skill-polish": (True, "Use polish mode. I wrote this abstract myself; English is not my first language."),
}
KEYS = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}


def block(path):
    text = open(path, encoding="utf-8").read()
    m = re.search(r"```text\n(.*?)\n```", text, re.S)
    return (m.group(1) if m else text).strip()


def request(url, payload, headers, tries=4):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, headers=dict(headers, **{"Content-Type": "application/json"}),
                                     method="POST" if data else "GET")
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(10 * (attempt + 1))
                continue
            raise SystemExit("HTTP %d from the API: %s" % (e.code, body))
        except urllib.error.URLError as e:
            if attempt < tries - 1:
                time.sleep(10 * (attempt + 1))
                continue
            raise SystemExit("network error: %s" % e.reason)


def ask(provider, model, key, message):
    if provider == "gemini":
        url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model.replace("models/", "")
        out = request(url, {"contents": [{"role": "user", "parts": [{"text": message}]}]}, {"x-goog-api-key": key})
        parts = (out.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    out = request("https://api.openai.com/v1/chat/completions",
                  {"model": model, "messages": [{"role": "user", "content": message}]},
                  {"Authorization": "Bearer " + key})
    return (out.get("choices") or [{}])[0].get("message", {}).get("content", "").strip()


def list_models(provider, key):
    if provider == "gemini":
        out = request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", None, {"x-goog-api-key": key})
        names = [m["name"] for m in out.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    else:
        out = request("https://api.openai.com/v1/models", None, {"Authorization": "Bearer " + key})
        names = sorted(m["id"] for m in out.get("data", []))
    print("\n".join(names))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", choices=sorted(KEYS), required=True)
    ap.add_argument("--model", help="model id, for example from --list-models")
    ap.add_argument("--condition", choices=sorted(MESSAGES))
    ap.add_argument("--samples", default="h01-h16", help="drafts to run, such as h01-h08 or h01,h05 (default: all)")
    ap.add_argument("--block", default=os.path.join(ROOT, "prompts", "chatgpt-instructions.md"),
                    help="file holding the skill's chat-app block (default: prompts/chatgpt-instructions.md)")
    ap.add_argument("--name", help="condition folder name (default: own-<provider>-api-<condition>)")
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--force", action="store_true", help="redo texts that already have a reply")
    args = ap.parse_args(argv)
    key = os.environ.get(KEYS[args.provider], "").strip()
    if not key:
        print("Set %s in this terminal first (never paste a key into a chat or a file)." % KEYS[args.provider])
        return 2
    if args.list_models:
        list_models(args.provider, key)
        return 0
    if not args.model or not args.condition:
        ap.error("--model and --condition are required")
    use_block, line = MESSAGES[args.condition]
    prefix = block(args.block) + "\n\n" if use_block else ""
    cond = args.name or "own-%s-api-%s" % (args.provider, args.condition)
    rdir, odir = os.path.join(HERE, "replies", cond), os.path.join(HERE, "outputs", cond)
    os.makedirs(rdir, exist_ok=True)
    os.makedirs(odir, exist_ok=True)
    names = parse_samples(args.samples, sorted(f[:-3] for f in os.listdir(os.path.join(HERE, "drafts")) if f.endswith(".md")))
    with open(os.path.join(rdir, "_model.txt"), "w", encoding="utf-8") as fh:
        fh.write("provider: %s\nmodel: %s\ndate: %s\nblock: %s\n" % (
            args.provider, args.model, time.strftime("%Y-%m-%d"), os.path.relpath(args.block, ROOT) if use_block else "none"))
    for n in names:
        rpath = os.path.join(rdir, n + ".md")
        if os.path.exists(rpath) and not args.force:
            print("  %-16s skipped (reply exists)" % n)
            continue
        draft = open(os.path.join(HERE, "drafts", n + ".md"), encoding="utf-8").read().strip()
        reply = ask(args.provider, args.model, key, prefix + line + "\n\n" + draft)
        with open(rpath, "w", encoding="utf-8") as fh:
            fh.write(reply + "\n")
        text, cov, ratio = extract_abstract(reply, draft)
        ok = bool(text) and cov >= 0.7 and 0.7 <= ratio <= 1.3
        if ok:
            with open(os.path.join(odir, n + ".md"), "w", encoding="utf-8") as fh:
                fh.write(text.strip() + "\n")
        flag = "ok   " if ok else "CHECK (no output written: read the reply)"
        print("  %-16s %s words vs draft %.2f, words found in the draft %.0f%%" % (n, flag, ratio, cov * 100))
        time.sleep(2)
    print("Saved under eval/own-writing/{replies,outputs}/%s/. Scan the outputs on GPTZero with condition %s." % (cond, cond))
    return 0


if __name__ == "__main__":
    sys.exit(main())
