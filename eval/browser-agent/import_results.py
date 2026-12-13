#!/usr/bin/env python3
"""Import results that a browser agent returned as files instead of saving them through the kit server.

  python3 eval/browser-agent/import_results.py results-part-A.md [more files ...]
  python3 eval/browser-agent/import_results.py results.zip
  python3 eval/browser-agent/import_results.py rows.csv
  python3 eval/browser-agent/import_results.py --check results-part-A.md     # validate only, write nothing

A results file is Markdown with blocks between a line '===== FILE: <path> =====' and a line
'===== END FILE =====' (START-HERE.md). A block for eval/results/gptzero.csv appends its rows to that file;
any other block saves a text. The rules are the kit server's (kit_server.py): the same 13 CSV columns, and
texts only as .md files under eval/outputs/<new condition>/, eval/heldout/, eval/ab/, or
eval/own-writing/{outputs,replies}/<condition>/. A .csv file appends rows. A .zip may hold .md texts under
their paths and .csv files of rows. If any block in the input is invalid, nothing is written.
"""
import argparse
import os
import re
import sys
import textwrap
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit_server as ks  # noqa: E402

BLOCK = re.compile(r"^[ \t]*=====[ \t]*FILE:[ \t]*(?P<path>.+?)[ \t]*=====[ \t]*$(?P<body>.*?)"
                   r"^[ \t]*=====[ \t]*END FILE[ \t]*=====[ \t]*$", re.M | re.S)
CSV_TARGETS = ("eval/results/gptzero.csv", "gptzero.csv", "eval/results/gptzero-rows.csv")


def normalize(path):
    """Accept paths with a leading kit folder (write-like-2021-test-kit/eval/...) or a leading slash."""
    path = path.strip().strip("`").replace("\\", "/").lstrip("/")
    i = path.find("eval/")
    return path[i:] if i > 0 else path


def body_text(body):
    text = textwrap.dedent(body.replace("\r\n", "\n")).strip("\n")
    fenced = re.match(r"^```[\w-]*\n(.*)\n```$", text, re.S)  # an agent may wrap a block in a code fence
    return fenced.group(1) if fenced else text


def items_from(path):
    """(kind, target, content) for every block in one input file."""
    name = path.lower()
    if name.endswith(".zip"):
        out = []
        with zipfile.ZipFile(path) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                data = zf.read(info).decode("utf-8")
                target = normalize(info.filename)
                if target.endswith(".csv"):
                    out.append(("csv", target, data))
                elif target.endswith(".md") and BLOCK.search(data):
                    out.extend(items_from_text(data))
                else:
                    out.append(("text", target, data))
        return out
    with open(path, encoding="utf-8") as fh:
        data = fh.read()
    if name.endswith(".csv"):
        return [("csv", "eval/results/gptzero.csv", data)]
    return items_from_text(data)


def items_from_text(data):
    out = []
    for m in BLOCK.finditer(data.replace("\r\n", "\n")):
        target = normalize(m.group("path"))
        kind = "csv" if target in CSV_TARGETS or target.endswith(".csv") else "text"
        out.append((kind, target, body_text(m.group("body"))))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+", help="results files (.md bundles, .csv, or .zip)")
    ap.add_argument("--check", action="store_true", help="validate only; write nothing")
    ap.add_argument("--root", help=argparse.SUPPRESS)  # for tests: write under another repository root
    args = ap.parse_args(argv)
    if args.root:
        ks.ROOT = os.path.abspath(args.root)
        ks.CSV_PATH = os.path.join(ks.ROOT, "eval", "results", "gptzero.csv")
        ks.LOG_PATH = os.path.join(ks.ROOT, "eval", "results", "submissions.log")

    items, problems = [], []
    for f in args.files:
        found = items_from(f)
        if not found:
            problems.append("%s: no '===== FILE: <path> =====' blocks found" % f)
        items.extend(found)
    n_rows = 0
    for kind, target, content in items:
        if kind == "csv":
            if target not in CSV_TARGETS and not target.endswith("gptzero.csv"):
                problems.append("%s: CSV rows go to eval/results/gptzero.csv" % target)
                continue
            rows, errors = ks.parse_csv(content)
            problems.extend("%s: %s" % (target, e) for e in errors)
            n_rows += len(rows)
        else:
            problem = ks.check_path(target)
            if problem:
                problems.append(problem)
            elif not content.strip():
                problems.append("%s: empty text" % target)
    texts = sum(1 for k, _, _ in items if k == "text")
    if problems:
        print("Nothing imported. Fix these and run again:")
        for p in problems:
            print("  - " + p)
        return 1
    print("%d texts and %d GPTZero rows are valid." % (texts, n_rows))
    if args.check:
        return 0
    for kind, target, content in items:
        ok, msg = ks.save_csv(content) if kind == "csv" else ks.save_text(target, content)
        print(("  " if ok else "  FAILED: ") + msg)
        if not ok:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
