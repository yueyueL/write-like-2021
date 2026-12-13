#!/usr/bin/env python3
"""Run scripts/scan.py on every benchmark output against its original. Standard library only.

  python3 eval/scan_all.py                 # writes eval/results/scan.csv and prints a summary table

For each condition folder in eval/outputs/ (and the originals in eval/samples/), records the tell
index, sentence statistics, and fidelity: numbers and citations kept, shared four-grams, length ratio.
"""
import csv
import glob
import json
import os
import statistics
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN = os.path.join(ROOT, "scripts", "scan.py")
ORDER = ["samples", "blader-humanizer", "aiscientists-academic-humanizer", "matsui-humanizer-academic",
         "ours-polish", "ours-rebuild", "ours-rebuild-specifics"]


def scan(path, original=None):
    cmd = [sys.executable, SCAN, "--json", path] + (["--original", original] if original else [])
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return list(json.loads(out).values())[0]


def main():
    rows = []
    conds = [("samples", os.path.join(ROOT, "eval", "samples"))]
    for d in sorted(glob.glob(os.path.join(ROOT, "eval", "outputs", "*"))):
        if os.path.isdir(d):
            conds.append((os.path.basename(d), d))
    for cond, folder in conds:
        for f in sorted(glob.glob(os.path.join(folder, "*.md"))):
            name = os.path.basename(f)
            orig = os.path.join(ROOT, "eval", "samples", name)
            res = scan(f, None if cond == "samples" else orig)
            st, fid = res["stats"], res.get("fidelity")
            rows.append({
                "condition": cond, "sample": name[:-3], "tell_index": res["tell_index"], "words": st.get("words"),
                "mean_sentence": st.get("mean_sentence"), "share_le10": st.get("share_le10"),
                "numbers_kept": fid["numbers"]["kept"] if fid else "", "numbers_total": fid["numbers"]["original"] if fid else "",
                "citations_kept": fid["citations"]["kept"] if fid else "", "citations_total": fid["citations"]["original"] if fid else "",
                "shared_4grams": fid["shared_4grams"] if fid else "", "length_ratio": fid["length_ratio"] if fid else "",
            })
    os.makedirs(os.path.join(ROOT, "eval", "results"), exist_ok=True)
    out = os.path.join(ROOT, "eval", "results", "scan.csv")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("| Condition | Tell index (mean) | Mean sentence | Numbers kept | Citations kept | Shared 4-grams | Length ratio |")
    print("|---|---|---|---|---|---|---|")
    present = [c for c in ORDER if any(r["condition"] == c for r in rows)]
    present += sorted({r["condition"] for r in rows} - set(present))
    for c in present:
        rs = [r for r in rows if r["condition"] == c]
        ti = statistics.mean(r["tell_index"] for r in rs)
        ms = statistics.mean(r["mean_sentence"] for r in rs)
        if c == "samples":
            print("| %s | %.0f | %.1f | - | - | - | - |" % (c, ti, ms))
            continue
        nk, nt = sum(r["numbers_kept"] for r in rs), sum(r["numbers_total"] for r in rs)
        ck, ct = sum(r["citations_kept"] for r in rs), sum(r["citations_total"] for r in rs)
        sh = statistics.mean(r["shared_4grams"] for r in rs)
        lr = statistics.mean(r["length_ratio"] for r in rs)
        print("| %s | %.0f | %.1f | %d/%d | %d/%d | %.2f | %.2f |" % (c, ti, ms, nk, nt, ck, ct, sh, lr))
    return 0


if __name__ == "__main__":
    sys.exit(main())
