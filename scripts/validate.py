#!/usr/bin/env python3
"""Check that the package files agree with each other. Standard library only.

  python3 scripts/validate.py
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def check(cond, msg):
    if not cond:
        errors.append(msg)


skill = read("SKILL.md")
m = re.match(r"^---\n(.*?)\n---\n(.*)$", skill, re.S)
check(m is not None, "SKILL.md must start with YAML front matter")
front, body = (m.group(1), m.group(2)) if m else ("", skill)
name = re.search(r"^name:\s*(\S+)", front, re.M)
check(name and name.group(1) == "write-like-2021", "front matter name must be write-like-2021")
desc_m = re.search(r"^description:\s*\|\n((?:  .*\n?)+)", front, re.M)
desc = " ".join(line.strip() for line in desc_m.group(1).splitlines()) if desc_m else ""
check(0 < len(desc) <= 1024, "description must be 1 to 1024 characters (is %d)" % len(desc))
version_m = re.search(r'^\s+version:\s*"([^"]+)"', front, re.M)
version = version_m.group(1) if version_m else None
check(version is not None, "metadata.version missing in SKILL.md")

first_sentence = desc.split(". ")[0].rstrip(".") + "."
for rel in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"):
    data = json.loads(read(rel))
    check(data.get("version") == version, "%s version %s != SKILL.md %s" % (rel, data.get("version"), version))
    check(data.get("description") == first_sentence, "%s description must equal the first sentence of the SKILL.md description" % rel)
market = json.loads(read(".claude-plugin/marketplace.json"))
check(market["plugins"][0]["description"] == first_sentence, "marketplace.json description must equal the first sentence")
check(json.loads(read("package.json"))["description"] == first_sentence, "package.json description must equal the first sentence")

changelog = read("CHANGELOG.md")
heading = re.search(r"^## (?:\[)?(\d+\.\d+\.\d+)", changelog, re.M)
check(heading and heading.group(1) == version, "first CHANGELOG version heading must be %s" % version)

words = len(re.findall(r"\S+", body))

nums = [int(n) for n in re.findall(r"^§(\d+)\.", body, re.M)]
check(nums == list(range(1, len(nums) + 1)), "patterns must be numbered §1..§N without gaps or repeats: %s" % nums)
readme = read("README.md")
check(("%d tells" % len(nums)) in readme, "README must mention the pattern count as '%d tells'" % len(nums))

for rel in ("SKILL.md", "prompts/blind-writer.md", "prompts/chatgpt-instructions.md"):
    check("—" not in read(rel), "%s must not contain em dashes (models copy the style of their instructions)" % rel)

gpt = re.search(r"```text\n(.*?)\n```", read("prompts/chatgpt-instructions.md"), re.S)
check(gpt is not None, "prompts/chatgpt-instructions.md needs a ```text block")

for rel in re.findall(r"`((?:references|prompts|scripts)/[\w./-]+)`", skill):
    check(os.path.exists(os.path.join(ROOT, rel)), "SKILL.md points to missing file %s" % rel)

# Every usage pattern the scanner flags must be explained in references/proofread.md.
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import scan  # noqa: E402

proofread = read("references/proofread.md").lower()
for label, _ in scan.USAGE:
    key = label.split(":")[0].strip().lower()
    check(key in proofread, "scan.py usage pattern '%s' is not described in references/proofread.md" % key)

# The scanner must still separate a strong AI sample from a clean rewrite.
scan = os.path.join(ROOT, "scripts", "scan.py")
out = subprocess.run([sys.executable, scan, "--json", os.path.join(ROOT, "eval", "samples", "01-abstract-se.md")],
                     capture_output=True, text=True)
check(out.returncode == 0, "scan.py failed: %s" % out.stderr[:300])
if out.returncode == 0:
    idx = list(json.loads(out.stdout).values())[0]["tell_index"]
    check(idx >= 60, "scan.py tell index on eval/samples/01 should be high (is %d)" % idx)

if errors:
    print("validate: %d problem(s)" % len(errors))
    for e in errors:
        print("  - " + e)
    sys.exit(1)
print("validate: ok (version %s, %d patterns, SKILL.md body %d words)" % (version, len(nums), words))
