#!/usr/bin/env python3
"""Score the own-writing test. Standard library only.

  python3 eval/own-writing/score.py                       # print the tables, write eval/results/OWN-WRITING.md
  python3 eval/own-writing/score.py --outputs DIR --no-write   # score another folder of condition folders

For each condition folder in eval/own-writing/outputs/ and each text in it:
  - planted errors (answer-key.json): fixed exactly (the author's original words are back), changed another
    way (neither the original nor the error is there: another fix or a rewrite), or missed (the error is still
    there);
  - words changed against the draft and against the human original (scripts/scan.py, word-level edits);
  - tell index, usage slips left, and numbers kept (scripts/scan.py);
  - GPTZero verdicts from eval/results/gptzero.csv, where the condition is the folder name and the sample is
    the file name without .md. The originals are condition "human" and the drafts "own-draft".
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, HERE)
import scan  # noqa: E402
from make_drafts import TOKEN  # noqa: E402

LABELS = {
    "human": "Originals (human-written)",
    "own-draft": "Drafts (originals + planted errors)",
    "own-proofread": "Write Like 2021 in claude.ai, proofread",
    "own-plain-grammar": "Plain claude.ai: \"fix the grammar only\"",
    "own-plain-polish": "Plain claude.ai: \"polish the English\"",
    "own-polish": "Write Like 2021 in claude.ai, polish",
    "own-auto": "Write Like 2021 in claude.ai, mode chosen by the skill",
}
ROUTES = [("gemini", "Gemini"), ("chatgpt", "ChatGPT"), ("gemini-api", "Gemini API"), ("openai-api", "OpenAI API")]
MODES = [("proofread", "Write Like 2021 block in %s, proofread"), ("grammar", "Plain %s: \"fix the grammar only\""),
         ("polish", "Plain %s: \"polish the English\""),
         ("auto-polish", "Write Like 2021 block in %s, the same \"polish the English\" request"),
         ("skill-polish", "Write Like 2021 block in %s, polish"),
         ("auto", "Write Like 2021 block in %s, mode chosen by the skill")]
CLAUDE_ORDER = ["own-proofread", "own-plain-grammar", "own-plain-polish", "own-polish", "own-auto"]
NAME_RE = re.compile(r"^own-(%s)-(%s)(?:-ab(\d+))?$" % ("|".join(r for r, _ in ROUTES), "|".join(m for m, _ in MODES)))


def label(cond):
    """Readable name of a condition: own-<route>-<mode>, optionally -ab<N> for an A/B variant of the block."""
    if cond in LABELS:
        return LABELS[cond]
    m = NAME_RE.match(cond)
    if not m:
        return cond
    text = dict(MODES)[m.group(2)] % dict(ROUTES)[m.group(1)]
    return text + (" (A/B variant %s)" % m.group(3) if m.group(3) else "")


def order_key(cond):
    if cond in CLAUDE_ORDER:
        return (0, CLAUDE_ORDER.index(cond), 0, cond)
    m = NAME_RE.match(cond)
    if m:
        return (1 + [r for r, _ in ROUTES].index(m.group(1)), [x for x, _ in MODES].index(m.group(2)),
                int(m.group(3) or 0), cond)
    return (9, 0, 0, cond)


def parse_samples(spec, names):
    """Draft names selected by a spec such as "h01-h08", "h01,h05,h13", or "all"."""
    if not spec or spec == "all":
        return list(names)
    picked = []
    for part in spec.split(","):
        part = part.strip().lower()
        m = re.match(r"^h(\d+)(?:-h?(\d+))?$", part)
        if not m:
            raise SystemExit("bad sample spec: %s (use h01-h08 or h01,h05)" % part)
        lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
        picked += [n for n in names if lo <= int(n[1:3]) <= hi and n not in picked]
    return picked


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()


def toks(text):
    return [m.group(0).lower() for m in TOKEN.finditer(text)]


def has(seq, sub):
    n = len(sub)
    return any(seq[i:i + n] == sub for i in range(len(seq) - n + 1))


def score_text(name, out_text, key, draft, original):
    out_t = toks(out_text)
    fates = Counter()
    missed = []
    for e in key["errors"]:
        if has(out_t, e["fixed_window"].split()):
            fates["fixed"] += 1
        elif has(out_t, e["error_window"].split()):
            fates["missed"] += 1
            missed.append("%s %s: %s" % (name, e["type"], e["error_window"]))
        else:
            fates["changed"] += 1
    d_prep, o_prep, x_prep = scan.prepare(draft, "md"), scan.prepare(original, "md"), scan.prepare(out_text, "md")
    vs_draft, n_draft = scan.changed_words(d_prep, x_prep)
    vs_orig, n_orig = scan.changed_words(o_prep, x_prep)
    res = scan.scan_text(x_prep, "md", raw=out_text)
    d_num, x_num = scan.number_tokens(d_prep), scan.number_tokens(x_prep)
    return {
        "errors": len(key["errors"]), "fates": fates, "missed": missed,
        "changed_vs_draft": vs_draft / n_draft if n_draft else 0.0,
        "changed_vs_original": vs_orig / n_orig if n_orig else 0.0,
        "tell_index": res["tell_index"], "usage_left": len(res["usage"]),
        "numbers": (sum((d_num & x_num).values()), sum(d_num.values())),
        "length_ratio": len(scan.words(x_prep)) / max(1, len(scan.words(d_prep))),
        "warnings": [w for w, bad in (("starts with a heading or a preface", out_text.lstrip().startswith(("#", "Here", "**"))),
                                      ("much shorter than the draft", len(x_prep.split()) < 0.6 * len(d_prep.split())),
                                      ("much longer than the draft", len(x_prep.split()) > 1.5 * len(d_prep.split())))
                     if bad],
    }


def gptzero(csv_path):
    """Latest row per (condition, sample, run); per sample the majority class, the mean AI share, and tags."""
    latest = {}
    if os.path.exists(csv_path):
        with open(csv_path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                latest[(r["condition"].strip(), r["sample"].strip(), (r.get("run") or "").strip())] = r
    by = defaultdict(lambda: defaultdict(list))
    for (c, s, _), r in latest.items():
        by[c][s].append(r)
    out = {}
    for c, samples in by.items():
        out[c] = {}
        for s, rows in samples.items():
            classes = [(r.get("predicted_class") or "").strip().lower()[:1] for r in rows]
            cls = max(set(classes), key=classes.count) if classes else ""
            ai = [float((r.get("ai") or "").strip().rstrip("%")) for r in rows if (r.get("ai") or "").strip().rstrip("%").replace(".", "", 1).isdigit()]
            notes = " ".join((r.get("notes") or "") for r in rows).lower()
            out[c][s] = {"class": {"h": "human", "m": "mixed", "a": "ai"}.get(cls, ""), "ai": statistics.mean(ai) if ai else None,
                         "polished": "polish" in notes, "paraphrased": "paraphras" in notes, "scans": len(rows)}
    return out


def pct(x):
    return "%.0f%%" % (100 * x)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outputs", default=os.path.join(HERE, "outputs"), help="folder of condition folders")
    ap.add_argument("--csv", default=os.path.join(ROOT, "eval", "results", "gptzero.csv"))
    ap.add_argument("--write", default=os.path.join(ROOT, "eval", "results", "OWN-WRITING.md"))
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--samples", default="all", help="score only these drafts, such as h01-h08 or h01,h05")
    args = ap.parse_args(argv)

    key = json.load(open(os.path.join(HERE, "answer-key.json"), encoding="utf-8"))["texts"]
    names = parse_samples(args.samples, sorted(key))
    drafts = {n: read(os.path.join(HERE, "drafts", n + ".md")) for n in names}
    originals = {n: read(os.path.join(ROOT, "eval", "human", n + ".md")) for n in names}
    conds = []
    if os.path.isdir(args.outputs):
        found = sorted(d for d in os.listdir(args.outputs) if os.path.isdir(os.path.join(args.outputs, d)))
        conds = sorted(found, key=order_key)
    scores = defaultdict(dict)
    for n in names:  # reference rows
        scores["own-draft"][n] = score_text(n, drafts[n], key[n], drafts[n], originals[n])
    for c in conds:
        for n in names:
            path = os.path.join(args.outputs, c, n + ".md")
            if os.path.exists(path):
                scores[c][n] = score_text(n, read(path), key[n], drafts[n], originals[n])
    gz = gptzero(args.csv)

    lines = ["# Own-writing test: results", "",
             "Generated by `eval/own-writing/score.py` on %s. Inputs: the %d human-written abstracts in `eval/human/` "
             "with %d planted errors (`eval/own-writing/answer-key.json`); see `eval/own-writing/README.md`." % (
                 dt.date.today().isoformat(), len(names), sum(len(key[n]["errors"]) for n in names)), "",
             "| Condition | Texts | GPTZero human / mixed / AI | Mean AI | Tagged AI Polished | Planted errors fixed exactly "
             "| Changed another way | Missed | Words changed vs draft, median (range) | Tell index, mean | Usage slips left | Numbers kept |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def gz_cells(c, subset):
        g = gz.get(c, {})
        got = [g[s] for s in subset if s in g]
        if not got:
            return ["not scanned", "", ""]
        cl = Counter(x["class"] for x in got)
        ai = [x["ai"] for x in got if x["ai"] is not None]
        return ["%d / %d / %d (of %d)" % (cl["human"], cl["mixed"], cl["ai"], len(got)),
                "%.0f%%" % statistics.mean(ai) if ai else "", str(sum(1 for x in got if x["polished"]))]

    lines.append("| %s | %d | %s | %s | %s | | | | | %s | %s | |" % tuple(
        [LABELS["human"], len(names)] + gz_cells("human", names)
        + ["%.0f" % statistics.mean(scan.scan_text(scan.prepare(originals[n], "md"), "md")["tell_index"] for n in names),
           str(sum(len(scan.scan_text(scan.prepare(originals[n], "md"), "md")["usage"]) for n in names))]))
    for c in ["own-draft"] + conds:
        rows = scores[c]
        if not rows:
            continue
        fates = sum((r["fates"] for r in rows.values()), Counter())
        total = sum(r["errors"] for r in rows.values())
        cw = [r["changed_vs_draft"] for r in rows.values()]
        nk = sum(r["numbers"][0] for r in rows.values())
        nt = sum(r["numbers"][1] for r in rows.values())
        lines.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s (%s to %s) | %.0f | %d | %d/%d |" % tuple(
            [label(c), len(rows)] + gz_cells(c, list(rows))
            + ["%d/%d (%s)" % (fates["fixed"], total, pct(fates["fixed"] / total)), str(fates["changed"]), str(fates["missed"]),
               pct(statistics.median(cw)), pct(min(cw)), pct(max(cw)),
               statistics.mean(r["tell_index"] for r in rows.values()), sum(r["usage_left"] for r in rows.values()), nk, nt]))
    lines += ["", "Planted errors: an exact fix restores the author's original words around the error; \"changed another way\" "
              "means neither the original nor the error is there (another valid fix, or a rewrite of the passage). "
              "Words changed counts replaced, inserted, and deleted words against the draft. GPTZero: the majority verdict "
              "per text over its scans; \"Tagged AI Polished\" counts texts whose notes record that tag."]

    if conds:
        lines += ["", "## Per text", "", "Cell: GPTZero verdict (H, M, A, or - if not scanned), then words changed against the draft.", "",
                  "| Sample | " + " | ".join(["own-draft"] + conds) + " |", "|---|" + "---|" * (len(conds) + 1)]
        for n in names:
            cells = []
            for c in ["own-draft"] + conds:
                r = scores[c].get(n)
                g = gz.get(c, {}).get(n)
                v = (g["class"][:1].upper() if g and g["class"] else "-")
                cells.append("%s %s" % (v, pct(r["changed_vs_draft"])) if r else "")
            lines.append("| %s | %s |" % (n, " | ".join(cells)))
        lines += ["", "## Missed planted errors", ""]
        for c in conds:
            missed = [m for r in scores[c].values() for m in r["missed"]]
            lines.append("- %s (%d): %s" % (c, len(missed), "; ".join(missed) if missed else "none"))
        warn = ["%s/%s: %s" % (c, n, ", ".join(r["warnings"])) for c in conds for n, r in scores[c].items() if r["warnings"]]
        if warn:
            lines += ["", "## Check these files", ""] + ["- " + w for w in warn]
    text = "\n".join(lines) + "\n"
    print(text)
    if not args.no_write:
        with open(args.write, "w", encoding="utf-8") as fh:
            fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
