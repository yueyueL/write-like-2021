#!/usr/bin/env python3
"""Summarize detector results as Markdown tables. Standard library only.

  python3 eval/report.py                              # reads eval/results/gptzero.csv
  python3 eval/report.py eval/results/local.csv       # any CSV with the same columns
  python3 eval/report.py --write eval/results/SUMMARY.md

CSV columns (extra columns are ignored): condition, sample, run, predicted_class, ai, mixed, human.
Probabilities may be fractions (0.97) or percentages (97 or 97%). Rows can come from
scripts/gptzero_check.py, from eval/local_detectors.py, or be typed in by hand from the GPTZero web app.
When a (condition, sample, run) appears more than once, the last row wins: append a corrected row
instead of editing the file. Conditions that share the same samples get their own per-sample table.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict

ORDER = ["human", "samples", "blader-humanizer", "aiscientists-academic-humanizer", "matsui-humanizer-academic",
         "ours-polish", "ours-rebuild", "ours-rebuild-specifics",
         "claude-web-rebuild", "claude-web-rebuild-specifics", "claude-web-blind-writer-alt",
         "heldout-samples", "heldout-rebuild", "heldout-rebuild-specifics", "ab-old", "ab-new", "ab-paste-old",
         "own-draft", "own-proofread", "own-plain-grammar", "own-plain-polish", "own-polish", "own-auto",
         "own-gemini-proofread", "own-gemini-grammar", "own-gemini-polish", "own-gemini-auto-polish",
         "own-gemini-skill-polish", "own-gemini-auto",
         "own-chatgpt-proofread", "own-chatgpt-grammar", "own-chatgpt-polish", "own-chatgpt-auto-polish",
         "own-chatgpt-skill-polish", "own-chatgpt-auto"]


def num(v):
    """'97%' and '97' are percentages; '0.97' is a fraction. Write web results with a % sign."""
    if v is None:
        return None
    s = str(v).strip()
    if not s:
        return None
    pct = s.endswith("%")
    try:
        x = float(s.rstrip("%").strip())
    except ValueError:
        return None
    return x / 100.0 if (pct or x > 1.0) else x


def cls(v):
    v = (v or "").strip().lower()
    if not v:
        return ""
    if v.startswith("h"):
        return "human"
    if v.startswith("m"):
        return "mixed"
    return "ai"


def load(paths):
    rows = []
    for p in paths:
        with open(p, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rows.append(r)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="*", default=["eval/results/gptzero.csv"])
    ap.add_argument("--metric", default="ai", help="column to summarize (default: ai)")
    ap.add_argument("--write", help="also write the Markdown to this file")
    args = ap.parse_args(argv)
    rows = load(args.csv)
    if not rows:
        print("no rows", file=sys.stderr)
        return 1
    latest = {}
    for r in rows:
        key = (r.get("condition", "").strip(), r.get("sample", "").strip(), (r.get("run") or "").strip())
        latest[key] = r
    by_cond = defaultdict(lambda: defaultdict(list))
    classes = defaultdict(lambda: defaultdict(list))
    scans = defaultdict(int)
    for (c, s, _), r in latest.items():
        x = num(r.get(args.metric))
        if x is not None:
            by_cond[c][s].append(x)
            scans[c] += 1
        k = cls(r.get("predicted_class"))
        if k:
            classes[c][s].append(k)
    conds = [c for c in ORDER if c in by_cond] + sorted(c for c in by_cond if c not in ORDER)
    out = []
    dropped = len(rows) - len(latest)
    out.append("%d rows, %d after keeping the last row per condition, sample and run." % (len(rows), len(latest))
               if dropped else "%d rows." % len(rows))
    out.append("")
    out.append("| Condition | Texts | Scans | Mean %s | Median | Human | Mixed | AI |" % args.metric)
    out.append("|---|---|---|---|---|---|---|---|")
    for c in conds:
        means = [statistics.mean(v) for v in by_cond[c].values()]
        votes = [max(set(v), key=v.count) for v in classes[c].values() if v]
        out.append("| %s | %d | %d | %.2f | %.2f | %d | %d | %d |" % (
            c, len(means), scans[c], statistics.mean(means), statistics.median(means),
            votes.count("human"), votes.count("mixed"), votes.count("ai")))
    groups = defaultdict(list)
    for c in conds:
        groups[tuple(sorted(by_cond[c]))].append(c)
    for samples, members in groups.items():
        out.append("")
        out.append("| Sample | " + " | ".join(members) + " |")
        out.append("|---|" + "---|" * len(members))
        for s in samples:
            cells = []
            for c in members:
                v = by_cond[c].get(s)
                k = classes[c].get(s)
                tag = (" " + max(set(k), key=k.count)[0].upper()) if k else ""
                cells.append("%.2f%s" % (statistics.mean(v), tag) if v else "")
            out.append("| %s | %s |" % (s, " | ".join(cells)))
    text = "\n".join(out)
    print(text)
    if args.write:
        with open(args.write, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
