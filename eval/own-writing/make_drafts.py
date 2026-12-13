#!/usr/bin/env python3
"""Make the drafts for the own-writing test: human-written abstracts with planted errors. Standard library only.

  python3 eval/own-writing/make_drafts.py            # writes eval/own-writing/drafts/ and answer-key.json
  python3 eval/own-writing/make_drafts.py --show     # also prints every planted error in its sentence

Each draft is one of the 16 human-written abstracts in eval/human/ (arXiv, 2019 and 2020, CC0) with four to six
planted grammar errors of the kinds non-native writers make, after the five error types of the CoNLL-2013
shared task: a missing article (ART), subject-verb agreement (SVA), a singular noun after a number or
quantifier (NN), a wrong or extra preposition or a dropped object (PREP), and an adjective where an adverb
belongs (WFORM). The abstracts keep their own natural errors as well. An exact fix of a planted error
restores the author's original words, so the fix rate can be measured. The choice of errors is seeded:
the script always writes the same drafts.

The errors are test inputs that measure correction. They are never a technique for output.
"""
import argparse
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
HUMAN = os.path.join(ROOT, "eval", "human")
SEED = "write-like-2021-own-writing-2026-12"
TOKEN = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")
MID = r"(?<=[a-z0-9,;)] )"  # inside a sentence: after a lowercase word, a number, a comma, or a parenthesis

THE_NEXT = ("same|first|end|number|use|impact|performance|response|rate|size|role|influence|spread|evolution|"
            "existence|formation|probability|possibility|necessity|relation|occurrence|ability|architecture|"
            "absence|course|magnitude|total|proposed|recent")
SVA_PLURAL = {"is": "are", "was": "were", "has": "have", "does": "do"}
COLLECTIVE = {"data", "number", "majority", "variety", "range", "set", "group", "series", "none", "percentage",
              "proportion", "fraction", "half", "rest", "total", "couple", "pair", "family", "team", "lot"}
VERBS_S = {
    "requires", "facilitates", "provides", "defines", "depends", "shows", "outperforms", "occurs", "makes",
    "explains", "applies", "enables", "combines", "involves", "demonstrates", "remains", "becomes", "performs",
    "shares", "aims", "focuses", "yields", "reveals", "ensures", "attempts", "offers", "allows", "gives",
    "encrypts", "hides", "introduces", "illustrates", "relies", "causes", "leads", "contains", "consists",
    "includes", "achieves", "improves", "reduces", "suggests", "indicates", "presents", "proposes", "describes",
    "identifies", "addresses", "captures", "supports", "exhibits", "emerges", "arises", "affects", "motivates",
    "guarantees", "mitigates", "preserves", "extends", "generalizes", "happens", "seems", "appears", "needs",
}
QUANT = r"(?:two|three|four|five|six|seven|eight|nine|ten|several|many|multiple|these|those|numerous|few|different|\d[\d,]*)"
NOUN_STOP = {"its", "this", "thus", "has", "was", "his", "less", "unless", "across", "always", "perhaps", "whereas",
             "besides", "towards", "afterwards", "series", "species", "means", "news", "lens", "chaos", "does", "goes",
             "yes", "plus", "versus", "bias", "gas", "status", "focus", "virus", "corpus", "basis", "thesis",
             "analysis", "process", "access", "success", "address", "class", "loss", "nexus", "consensus"}
COLLOCATIONS = [  # (pattern, replacement): the original phrase and its non-native variant
    (r"\b(depend(?:s|ed|ing)?) on\b", r"\1 of"),
    (r"\b(rel(?:y|ies|ied|ying)) on\b", r"\1 in"),
    (r"\b(based) on\b", r"\1 in"),
    (r"\b(consist(?:s|ed|ing)?) of\b", r"\1 from"),
    (r"\b(similar) to\b", r"\1 with"),
    (r"\b(different) from\b", r"\1 with"),
    (r"\b(focus(?:es|ed|ing)?) on\b", r"\1 in"),
    (r"\b(result(?:s|ed|ing)?) in\b", r"\1 to"),
    (r"\bin terms of\b", "in term of"),
    (r"\bat the same time\b", "in the same time"),
    (r"\b(impacts?) on\b", r"\1 to"),
    (r"\b(interested) in\b", r"\1 on"),
    (r"\b(contribut(?:e|es|ed|ing)) to\b", r"\1 for"),
    (r"\b(discuss(?:es|ed)?) (?=[a-z])", r"\1 about "),
    (r"\b([Dd]espite) (?!of\b)(?=[a-z])", r"\1 of "),
    (r"\b(enabl(?:e|es|ed)) [A-Za-z0-9]+ to\b", r"\1 to"),
]
ADVERBS = {
    "significantly": "significant", "substantially": "substantial", "considerably": "considerable",
    "effectively": "effective", "efficiently": "efficient", "accurately": "accurate", "consistently": "consistent",
    "rapidly": "rapid", "widely": "wide", "highly": "high", "easily": "easy", "strongly": "strong",
    "quickly": "quick", "dramatically": "dramatic", "readily": "ready", "jointly": "joint", "flexibly": "flexible",
    "initially": "initial", "proportionally": "proportional", "relatively": "relative",
    "theoretically": "theoretical", "automatically": "automatic", "continually": "continual",
    "indirectly": "indirect", "crucially": "crucial", "securely": "secure", "safely": "safe",
    "anonymously": "anonymous", "speculatively": "speculative", "simply": "simple", "precisely": "precise",
    "slightly": "slight", "mainly": "main", "increasingly": "increasing", "proportionately": "proportionate",
}
# Sites rejected after reading every planted error: the text at the site starts with the snippet. Explain each
# entry and regenerate after any change.
SKIP = {
    "h03-cs-CR": ["the necessity"],     # the clause is already ungrammatical, so no exact fix can be expected
    "h07-cs-LG": ["a small portions"],  # deleting "a" would correct the author's own error, not plant one
    "h11-cs-SE": ["costs reduction"],   # the author's phrase is already wrong, so restoring it is not a clean fix
    "h14-q-bio-PE": ["an exorbitant"],  # "exorbitant testing capacity" is correct without the article
    "h15-q-bio-PE": ["the evolution"],  # "how hard evolution towards ..." is acceptable without the article
}


def singular(noun):
    if noun.endswith("ies"):
        return noun[:-3] + "y"
    if noun.endswith(("sses", "shes", "ches", "xes")) and noun not in ("caches", "niches"):
        return noun[:-2]
    return noun[:-1]


def base_form(verb):
    """The verb without its third-person -s: applies -> apply, focuses -> focus, makes -> make."""
    if verb.endswith("ies"):
        return verb[:-3] + "y"
    if verb in ("focuses", "addresses"):
        return verb[:-2]
    return verb[:-1]


def sentence_spans(text):
    spans, start = [], 0
    for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z\"(])", text):
        spans.append((start, m.start()))
        start = m.end()
    spans.append((start, len(text)))
    return spans


def candidates(text):
    out = []

    def add(kind, start, end, new):
        out.append({"type": kind, "start": start, "end": end, "original": text[start:end], "error": new})

    for m in re.finditer(MID + r"(an?) (?!few\b|little\b|lot\b|priori\b|posteriori\b)(?=[a-z])", text):
        add("ART", m.start(), m.end(), "")
    for m in re.finditer(MID + r"the (?=(?:%s)\b)" % THE_NEXT, text):
        add("ART", m.start(), m.end(), "")
    for m in re.finditer(MID + r"(is|was|has|does)(?= [a-z])", text):
        before = [w.lower() for w in TOKEN.findall(text[max(0, m.start() - 40):m.start()])][-3:]
        if not COLLECTIVE.intersection(before):
            add("SVA", m.start(), m.end(), SVA_PLURAL[m.group(1)])
    for m in re.finditer(MID + r"([a-z]+)(?= )", text):
        w = m.group(1)
        if w in VERBS_S:
            add("SVA", m.start(), m.end(), base_form(w))
    for m in re.finditer(r"\b%s (?P<noun>[a-z][a-z-]{2,}s)\b" % QUANT, text):
        noun = m.group("noun")
        if noun in NOUN_STOP or noun.endswith(("ss", "us", "is", "ous", "ics", "yses", "eses")):
            continue
        add("NN", m.start("noun"), m.end("noun"), singular(noun))
    for pattern, repl in COLLOCATIONS:
        for m in re.finditer(pattern, text):
            add("PREP", m.start(), m.end(), m.expand(repl))
    for m in re.finditer(MID + r"([a-z]+ly)(?= [a-z])", text):
        if m.group(1) in ADVERBS:
            add("WFORM", m.start(), m.end(), ADVERBS[m.group(1)])
    return out


def choose(name, text, k):
    rng = random.Random("%s/%s" % (SEED, name))
    cands = [c for c in candidates(text) if not any(text[c["start"]:].startswith(x) for x in SKIP.get(name, []))]
    spans = sentence_spans(text)
    for c in cands:
        c["sentence"] = next(i for i, (a, b) in enumerate(spans) if a <= c["start"] < b + 1)
    rng.shuffle(cands)
    types = ["ART", "SVA", "NN", "PREP", "WFORM"]
    rng.shuffle(types)
    chosen, used_sent, per_type = [], set(), {}
    for _ in range(3):  # rounds over the types, at most two errors of a type per text
        for t in types:
            if len(chosen) >= k:
                break
            for c in cands:
                if c["type"] != t or c["sentence"] in used_sent or per_type.get(t, 0) >= 2:
                    continue
                if any(abs(c["start"] - o["start"]) < 25 for o in chosen):
                    continue
                chosen.append(c)
                used_sent.add(c["sentence"])
                per_type[t] = per_type.get(t, 0) + 1
                break
    return sorted(chosen, key=lambda c: c["start"])


def tokens_with_spans(text):
    return [(m.group(0).lower(), m.start(), m.end()) for m in TOKEN.finditer(text)]


def contains(seq, sub):
    n = len(sub)
    return sum(1 for i in range(len(seq) - n + 1) if seq[i:i + n] == sub)


def window(text, start, end, n):
    toks = tokens_with_spans(text)
    before = [t for t, a, b in toks if b <= start][-n:]
    inside = [t for t, a, b in toks if a >= start and b <= end]
    after = [t for t, a, b in toks if a >= end][:n]
    return before, inside, after


def build(name, text):
    k = max(4, min(6, round(len(TOKEN.findall(text)) / 45)))
    chosen = choose(name, text, k)
    draft, shift, placed = text, 0, []
    for c in chosen:  # left to right, tracking the offset change
        s, e = c["start"] + shift, c["end"] + shift
        draft = draft[:s] + c["error"] + draft[e:]
        placed.append((c, s, s + len(c["error"])))
        shift += len(c["error"]) - (c["end"] - c["start"])
    o_toks = [t for t, _, _ in tokens_with_spans(text)]
    d_toks = [t for t, _, _ in tokens_with_spans(draft)]
    errors = []
    for i, (c, ds, de) in enumerate(placed, 1):
        for n in (2, 3, 4, 5):
            ob, oi, oa = window(text, c["start"], c["end"], n)
            db, di, da = window(draft, ds, de, n)
            ow, ew = ob + oi + oa, db + di + da
            if contains(o_toks, ow) == 1 and contains(d_toks, ew) == 1 and not contains(d_toks, ow) \
                    and not contains(o_toks, ew):
                break
        sent_a, sent_b = next((a, b) for a, b in sentence_spans(draft) if a <= ds <= b + 1)
        errors.append({"id": i, "type": c["type"], "original": c["original"].strip(), "error": c["error"].strip(),
                       "fixed_window": " ".join(ow), "error_window": " ".join(ew),
                       "sentence": draft[sent_a:sent_b]})
    return draft, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--show", action="store_true", help="print every planted error in its sentence")
    args = ap.parse_args(argv)
    files = sorted(f for f in os.listdir(HUMAN) if re.match(r"h\d\d-.*\.md$", f))
    os.makedirs(os.path.join(HERE, "drafts"), exist_ok=True)
    key = {"seed": SEED, "source": "eval/human", "texts": {}}
    counts = {}
    for f in files:
        name = f[:-3]
        text = open(os.path.join(HUMAN, f), encoding="utf-8").read().strip()
        draft, errors = build(name, text)
        with open(os.path.join(HERE, "drafts", f), "w", encoding="utf-8") as fh:
            fh.write(draft + "\n")
        key["texts"][name] = {"words_original": len(TOKEN.findall(text)), "errors": errors}
        for e in errors:
            counts[e["type"]] = counts.get(e["type"], 0) + 1
        if args.show:
            print("== %s (%d errors)" % (name, len(errors)))
            for e in errors:
                print("  %-5s %r -> %r\n        %s" % (e["type"], e["original"], e["error"], e["sentence"]))
    with open(os.path.join(HERE, "answer-key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    total = sum(counts.values())
    print("%d drafts, %d planted errors: %s" % (len(files), total,
                                               ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
