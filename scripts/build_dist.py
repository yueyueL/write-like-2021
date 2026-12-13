#!/usr/bin/env python3
"""Build the two zip files in dist/. Standard library only.

  python3 scripts/build_dist.py

dist/write-like-2021-skill.zip
    The skill alone, for uploading to Claude (claude.ai or Claude Desktop: Settings, Capabilities, Skills)
    or to any agent that installs skills from a zip. Top folder: write-like-2021/.

dist/write-like-2021-test-kit.zip
    Everything a browser agent needs to test and improve the skill: the skill, the benchmark texts,
    ledgers, outputs, an empty GPTZero results file, and eval/browser-agent/START-HERE.md and TASKS.md
    at the top level. Top folder: write-like-2021-test-kit/.

"""
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
SKIP = {"__pycache__", ".DS_Store", "private", "incoming"}

SKILL_FILES = ["SKILL.md", "LICENSE", "references", "prompts", "scripts/scan.py", "scripts/exemplars.py", "scripts/online_refs.py", "scripts/template_check.py"]
KIT_FILES = SKILL_FILES + ["eval/README.md", "eval/prompts-used.md", "eval/samples", "eval/author-notes",
                           "eval/ledgers", "eval/outputs", "eval/human", "eval/own-writing"]
KIT_TOP = {"eval/browser-agent/START-HERE.md": "START-HERE.md", "eval/browser-agent/TASKS.md": "TASKS.md",
           "eval/browser-agent/TASKS-CHROME.md": "TASKS-CHROME.md", "eval/browser-agent/TASKS-AGY.md": "TASKS-AGY.md"}
CSV_HEADER = "date,condition,sample,run,predicted_class,ai,mixed,human,ai_paraphrased,confidence,words,source,notes\n"


def walk(rel):
    path = os.path.join(ROOT, rel)
    if os.path.isfile(path):
        yield rel
        return
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP)
        for name in sorted(filenames):
            if name not in SKIP:
                yield os.path.relpath(os.path.join(dirpath, name), ROOT)


def build(zip_name, top, entries, extra=None, generated=None):
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, zip_name)
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in entries:
            for f in walk(rel):
                zf.write(os.path.join(ROOT, f), "%s/%s" % (top, f))
                count += 1
        for src, dst in (extra or {}).items():
            zf.write(os.path.join(ROOT, src), "%s/%s" % (top, dst))
            count += 1
        for dst, content in (generated or {}).items():
            zf.writestr("%s/%s" % (top, dst), content)
            count += 1
    print("%-34s %3d files  %6.1f KB" % (zip_name, count, os.path.getsize(out) / 1024))
    return out


def main():
    build("write-like-2021-skill.zip", "write-like-2021", SKILL_FILES)
    build("write-like-2021-test-kit.zip", "write-like-2021-test-kit", KIT_FILES, extra=KIT_TOP,
          generated={"eval/results/gptzero.csv": CSV_HEADER})
    return 0


if __name__ == "__main__":
    sys.exit(main())
