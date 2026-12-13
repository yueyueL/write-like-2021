#!/usr/bin/env python3
"""Cut the corrected abstract out of each saved chat reply. Standard library only.

  python3 eval/own-writing/extract.py own-gemini-proofread           # replies/<condition>/ -> outputs/<condition>/
  python3 eval/own-writing/extract.py own-gemini-polish --force      # also overwrite outputs that exist

A reply holds the corrected abstract and whatever the chat added: a preface, a change list, notes, questions.
The abstract is the paragraph, or run of paragraphs, whose words best match the draft; change lists and other
list-like blocks are skipped, and struck-through words (~~old~~) are dropped. The script prints the match for
every text. A line marked CHECK writes no output: read that reply. If it holds the abstract in an odd layout,
save the model's own words as the output by hand, without correcting them; if it holds no abstract (the model
asked a question, for example), redo the chat or report the text as failed.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORD = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")
LIST_LINE = re.compile(r"^\s*(?:[-*+•]|\d+[.)]|\(?[a-z]\))\s+")


def words(text):
    return [w.lower() for w in WORD.findall(text)]


def clean(par):
    par = re.sub(r"~~.*?~~", "", par, flags=re.S)                          # struck-through text
    par = re.sub(r"(?m)^\s{0,3}>\s?", "", par)                             # block quotes
    par = re.sub(r"\*\*|__|(?<!\w)\*(?!\s)|(?<!\s)\*(?!\w)", "", par)     # bold and italic marks
    par = re.sub(r"^\s*(?:[A-Z][\w ()-]{0,40}):\s+(?=\S)", "", par)       # a leading label: "Polished abstract: ..."
    par = par.strip().strip("\"“”").strip()
    par = re.sub(r"[ \t]{2,}", " ", par)
    return re.sub(r"[ \t]+\n", "\n", par)


def listlike(par):
    lines = [ln for ln in par.splitlines() if ln.strip()]
    marks = sum(1 for ln in lines if LIST_LINE.match(ln) or "→" in ln or "->" in ln)
    return bool(lines) and marks / len(lines) > 0.5


def extract_abstract(reply, draft):
    """(text, coverage, length ratio): the best-matching run of paragraphs, cleaned."""
    text = re.sub(r"(?m)^\s*```[\w-]*\s*$", "", reply.replace("\r\n", "\n"))   # fence lines, keep the content
    text = re.sub(r"(?m)^\s*(?:#{1,6}\s.*|[-*_]{3,})\s*$", "", text)           # headings and rules
    pars = [clean(p) for p in re.split(r"\n\s*\n", text)]
    vocab = set(words(draft))
    n_draft = max(1, len(words(draft)))
    stats = []
    for p in pars:
        w = words(p)
        cov = sum(1 for x in w if x in vocab) / len(w) if w else 0.0
        stats.append((len(w), cov, listlike(p)))
    best, best_score = None, 0.0
    for i, (n, cov, lst) in enumerate(stats):
        if not lst and n >= 8 and n * cov > best_score:
            best, best_score = i, n * cov
    if best is None:
        return "", 0.0, 0.0
    lo = hi = best
    while lo > 0 and stats[lo - 1][0] >= 8 and stats[lo - 1][1] >= 0.6 and not stats[lo - 1][2]:
        lo -= 1
    while hi + 1 < len(stats) and stats[hi + 1][0] >= 8 and stats[hi + 1][1] >= 0.6 and not stats[hi + 1][2]:
        hi += 1
    chosen = "\n\n".join(p for p in pars[lo:hi + 1] if p)
    w = words(chosen)
    cov = sum(1 for x in w if x in vocab) / len(w) if w else 0.0
    return chosen, cov, len(w) / n_draft


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("conditions", nargs="+", help="condition folder names, such as own-gemini-proofread")
    ap.add_argument("--force", action="store_true", help="overwrite outputs that already exist")
    args = ap.parse_args(argv)
    flagged = 0
    for cond in args.conditions:
        rdir, odir = os.path.join(HERE, "replies", cond), os.path.join(HERE, "outputs", cond)
        if not os.path.isdir(rdir):
            print("%s: no replies folder (%s)" % (cond, rdir))
            flagged += 1
            continue
        os.makedirs(odir, exist_ok=True)
        for f in sorted(os.listdir(rdir)):
            if not f.endswith(".md"):
                continue
            draft_path = os.path.join(HERE, "drafts", f)
            if not os.path.exists(draft_path):
                print("  %-22s CHECK: no draft with this name" % f)
                flagged += 1
                continue
            out_path = os.path.join(odir, f)
            if os.path.exists(out_path) and not args.force:
                print("  %-22s kept (output exists; --force to redo)" % f)
                continue
            reply = open(os.path.join(rdir, f), encoding="utf-8").read()
            text, cov, ratio = extract_abstract(reply, open(draft_path, encoding="utf-8").read())
            bad = not text or cov < 0.7 or not 0.7 <= ratio <= 1.3
            flagged += bad
            if not bad:
                with open(out_path, "w", encoding="utf-8") as fh:
                    fh.write(text.strip() + "\n")
            print("  %-22s %s words vs draft %.2f, words found in the draft %.0f%%%s" % (
                f, "CHECK" if bad else "ok   ", ratio, cov * 100,
                "  (no output written: read the reply)" if bad else ""))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
