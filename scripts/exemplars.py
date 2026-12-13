#!/usr/bin/env python3
"""Search the pre-2020 licensed model-sentence bank and check drafts against Rule 7. Standard library only.

Usage:
  python3 scripts/exemplars.py --section abstract --function gap --length S --field ml "existing methods fail on..."
  python3 scripts/exemplars.py --paragraph --section introduction --moves background,gap,aim --field security
  python3 scripts/exemplars.py --paragraph draft_para.txt --section abstract --field life_med
  python3 scripts/exemplars.py --online --section introduction --function aim --field security -n 5 "draft sentence"
  python3 scripts/exemplars.py --check revised.md
  python3 scripts/exemplars.py --stats

Modes:
  default       Return the closest model sentences matching section, function, length, clause, field, and topic.
  --paragraph   Return real multi-sentence model paragraphs matching a move sequence (or inferred from input text).
  --check FILE  Enforce Rule 7: report every run of 6+ words shared with the bank that is not a generic frame
                (a 6-word run occurring in >= 3 distinct corpus papers). Exits 1 if violations exist, 0 if clean.
  --online      After the bank's results, add sentences from papers published before 2022 (see --before), found
                online through Crossref, Europe PMC, arXiv, and OpenAlex (scripts/online_refs.py). It sends at most
                eight topic words that already occur in the bank: never numbers, never the sentence itself.
"""
import argparse
import gzip
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _locate(name):
    """Find a data file in references/, next to this script, or in the working directory.

    The last two cover chat apps that store uploaded files in one flat folder.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    for folder in (os.path.join(ROOT, "references"), here, os.getcwd(), os.path.join(os.getcwd(), "references")):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            return path
    return os.path.join(ROOT, "references", name)


DEFAULT_BANK = _locate("exemplars.tsv.gz")
DEFAULT_FRAMES = _locate("generic-frames.tsv.gz")
DEFAULT_GENERIC_WORDS = _locate("generic-words.txt")
DEFAULT_WORD_CHOICES = _locate("word-choices.tsv")

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "of", "to", "in", "on", "at", "by", "for", "with", "from",
    "as", "is", "are", "was", "were", "be", "been", "being", "that", "this", "these", "those", "it",
    "its", "we", "our", "us", "they", "their", "them", "he", "she", "his", "her", "which", "who",
    "whom", "whose", "where", "when", "while", "whereas", "although", "though", "because", "since",
    "if", "than", "then", "into", "over", "under", "between", "through", "during", "before", "after",
    "about", "above", "below", "up", "down", "out", "off", "can", "could", "may", "might", "must",
    "will", "would", "should", "shall", "do", "does", "did", "have", "has", "had", "not", "no", "nor",
    "such", "more", "most", "less", "least", "very", "also", "only", "both", "each", "all", "any",
    "some", "many", "much", "few", "other", "another", "same", "different", "new", "one", "two",
    "three", "however", "thus", "therefore", "moreover", "furthermore", "additionally", "using",
    "used", "use", "based", "paper", "study", "work", "method", "approach", "results", "show", "shown",
}

WORD_ALPHA_RE = re.compile(r"[a-z]+")
SENT_SPLIT_RE = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z])")
# Online abstracts: structured-abstract labels to strip, and boilerplate sentences to skip
STRUCT_LABEL_RE = re.compile(
    r"^(?i:background|objectives?|aims?|purpose|introduction|context|methods?|materials and methods|design|setting|"
    r"participants|interventions?|measurements|results?|findings|conclusions?|discussion|significance|interpretation)"
    r"\s*[:.]?\s+(?=[A-Z])")
JUNK_RE = re.compile(r"\u00a9|copyright|all rights reserved|https?://|www\.|licensee|creative commons|this article is", re.I)

# Lightweight stdlib move inference for --paragraph when given raw prose
MOVE_HINTS = [
    ("future_work", re.compile(r"\b(?:future work|further research|next step|open direction)\b", re.I)),
    ("limitation", re.compile(r"\b(?:limitation|caveat|drawback|threat to validity|cannot rule out|may not generalize)\b", re.I)),
    ("transition", re.compile(r"\b(?:section \d|remainder of this paper|rest of this paper|we now turn)\b", re.I)),
    ("definition", re.compile(r"\b(?:is defined as|we define|refers to|known as|termed)\b", re.I)),
    ("aim", re.compile(r"\b(?:in this (?:paper|study|work),? we|we (?:propose|present|introduce|develop|design|investigate)|our (?:goal|aim|contribution))\b", re.I)),
    ("gap", re.compile(r"\b(?:however,|yet |existing (?:methods|approaches)|prior work|remains? (?:unclear|unexplored|challenging|open)|suffer(?:s)? from|fail(?:s)? to|little is known|challenge is)\b", re.I)),
    ("comparison", re.compile(r"\b(?:compared (?:to|with)|in contrast|unlike |outperform|baseline|whereas |higher than|lower than|consistent with)\b", re.I)),
    ("result", re.compile(r"(?:\b(?:results?|experiments?) (?:show|indicate|demonstrate|reveal)|we (?:find|found|observe|observed|achieve|achieved)|(?:\d+(?:\.\d+)?\s*%|\bp\s*[<=>]))", re.I)),
    ("prior_work", re.compile(r"(?:\bet al\.|\b(?:previous|prior|earlier) (?:studies|work|research) (?:have )?(?:shown|found|proposed)|it has been shown)", re.I)),
    ("method", re.compile(r"\b(?:we (?:use|used|train|trained|evaluate|evaluated|test|tested|collect|collected|apply|applied)|was (?:performed|conducted|measured|evaluated)|were (?:collected|analyzed|measured))\b", re.I)),
    ("implication", re.compile(r"\b(?:these (?:results?|findings) suggest|this suggests|implications? for|explanation is|may be due to)\b", re.I)),
]


def alpha_tokens(text):
    return WORD_ALPHA_RE.findall((text or "").lower())


def content_words(text):
    return {w for w in alpha_tokens(text) if len(w) >= 4 and w not in STOPWORDS}


def infer_move(sent, pos_ratio):
    for name, rx in MOVE_HINTS:
        if rx.search(sent):
            return name
    if pos_ratio < 0.35:
        return "background"
    if pos_ratio > 0.78:
        return "implication"
    return "method"


def load_bank(path=DEFAULT_BANK):
    if not os.path.exists(path):
        raise SystemExit(f"Bank file not found: {path}")
    rows = []
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        idx = {h: i for i, h in enumerate(header)}
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < len(header):
                continue
            rows.append({
                "text": parts[idx["text"]],
                "section": parts[idx["section"]],
                "function": parts[idx["function"]],
                "length_class": parts[idx["length_class"]],
                "words": int(parts[idx["words"]]),
                "clause_pattern": parts[idx["clause_pattern"]],
                "opening_pattern": parts[idx["opening_pattern"]],
                "skeleton": parts[idx["skeleton"]],
                "field": parts[idx["field"]],
                "year": parts[idx["year"]],
                "para_id": parts[idx["para_id"]],
                "para_pos": parts[idx["para_pos"]],
                "source": parts[idx["source"]],
                "license": parts[idx["license"]],
            })
    return rows


def load_generic_frames(path=DEFAULT_FRAMES):
    frames = set()
    if not os.path.exists(path):
        return frames
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        fh.readline()
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if parts and parts[0]:
                frames.add(parts[0])
    return frames


def load_generic_words(path=DEFAULT_GENERIC_WORDS):
    words = set()
    if not os.path.exists(path):
        raise SystemExit(f"Generic words file not found: {path}")
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            w = line.strip().lower()
            if w and not w.startswith("#"):
                words.add(w)
    return words


_CITE_PAREN_RE = re.compile(
    r"\((?:[^()]*?(?:19|20)\d\d[a-z]?[^()]*)\)|\[(?:\d+(?:\s*[-,\u2013]\s*\d+)*)\]"
)
_CITE_NARR_RE = re.compile(
    r"\b[A-Z][A-Za-z'-]+(?:\s+et\s+al\.?|\s+and\s+[A-Z][A-Za-z'-]+)\s*\((?:19|20)\d\d[a-z]?\)"
)
_TOKEN_SPLIT_RE = re.compile(
    r"(\[NAME\]|e\.g\.|i\.e\.|[A-Za-z0-9\u00C0-\u024F]+(?:[-'][A-Za-z0-9\u00C0-\u024F]+)*%?|[^A-Za-z0-9\u00C0-\u024F]+)"
)
_DETS = {
    "a", "an", "the", "this", "that", "these", "those", "our", "their", "its",
    "his", "her", "my", "such", "each", "every", "any", "some", "no", "both",
    "several", "many", "few", "more", "most", "other", "another",
}
_PRE_VERB = {
    "to", "can", "could", "may", "might", "must", "shall", "should", "will", "would",
    "do", "does", "did", "we", "they", "i", "not", "never", "often", "also", "still",
    "always", "usually", "then", "further", "directly", "automatically", "efficiently",
    "jointly", "simultaneously", "effectively", "previously", "recently", "typically",
    "generally", "commonly", "frequently", "widely", "rapidly", "easily", "readily",
    "successfully", "accurately", "quickly", "slowly", "strongly", "weakly", "poorly",
}
_AUX_BE_HAVE = {"is", "are", "was", "were", "be", "been", "being", "has", "have", "had"}
_NOUN_SUFFIXES = (
    "tion", "tions", "sion", "sions", "ment", "ments", "ness", "ity", "ities",
    "ance", "ances", "ence", "ences", "ism", "isms", "ist", "ists", "ship", "hood",
    "logy", "graph", "graphs", "gram", "grams", "metry", "scope", "scopes",
    "ocyte", "ocytes", "cyte", "cytes", "phage", "phages", "zyme", "zymes",
    "oma", "omas", "osis", "itis", "pathy", "genesis", "lysis", "trophy",
    "ware", "base", "bases", "node", "nodes", "cell", "cells", "gene", "genes",
    "virus", "viruses", "protein", "proteins", "acid", "acids", "layer", "layers",
)
_ADJ_SUFFIXES = (
    "al", "ic", "ical", "ive", "ous", "ious", "eous", "ful", "less",
    "able", "ible", "ary", "ory", "ent", "ant", "ish", "like", "wise", "ly",
)
_NOUN_EXCEPTIONS_ADJ = {
    "hospital", "animal", "animals", "crystal", "crystals", "metal", "metals",
    "mineral", "minerals", "chemical", "chemicals", "trial", "trials", "signal", "signals",
    "protocol", "protocols", "interval", "intervals", "individual", "individuals",
    "material", "materials", "portal", "portals", "canal", "canals", "petal", "petals",
    "mammal", "mammals", "coral", "corals", "spiral", "spirals", "journal", "journals",
    "terminal", "terminals", "manual", "manuals", "residual", "residuals",
    "patient", "patients", "student", "students", "client", "clients", "agent", "agents",
    "parent", "parents", "infant", "infants", "mutant", "mutants", "variant", "variants",
    "plant", "plants", "implant", "implants", "solvent", "solvents", "nutrient", "nutrients",
    "rodent", "rodents", "gradient", "gradients", "coefficient", "coefficients",
    "fragment", "fragments", "segment", "segments", "element", "elements", "moment", "moments",
    "document", "documents", "instrument", "instruments", "experiment", "experiments",
    "component", "components", "environment", "environments", "comment", "comments",
    "event", "events", "content", "contents", "extent", "intent", "accent",
    "category", "memory", "theory", "history", "trajectory", "inventory", "directory",
    "repository", "factory", "laboratory", "story", "territory", "boundary", "summary",
    "dictionary", "vocabulary", "library", "binary", "query", "century", "injury", "mercury",
    "antibiotic", "antibiotics", "metric", "metrics", "topic", "topics", "logic", "music",
    "traffic", "clinic", "clinics", "plastic", "plastics", "fabric", "statistic", "statistics",
    "derivative", "derivatives", "objective", "objectives", "perspective", "perspectives",
    "incentive", "incentives", "narrative", "narratives", "representative", "representatives",
    "assembly", "family", "supply", "fly", "reply", "anomaly", "monopoly",
}
_PREP_CONJ_PUNCT = {
    "of", "in", "on", "at", "by", "for", "with", "from", "to", "as", "into", "onto",
    "upon", "over", "under", "between", "among", "through", "during", "before", "after",
    "about", "around", "without", "within", "against", "across", "along", "via", "than",
    "up", "down", "out", "off", "back", "away", "together", "and", "or", "but", "nor",
    "that", "which", "who", "where", "when", "while", "whereas", "although", "though",
    "because", "since", "if", "unless", "is", "are", "was", "were", "be", "been", "has",
    "have", "had", "can", "could", "may", "might", "will", "would", "should", "must",
    "do", "does", "did",
}
_DET_MOD = _DETS - {"that", "both", "all", "more", "most"}


def _classify_slot(tok, is_sent_start, prev_low, next_low, next_is_punct):
    """Assign one of [NUM], [NAME], [V], [ADJ], [N] to a non-generic token (stdlib only)."""
    low = tok.lower()
    # 1. Numbers & measurements
    if tok[0].isdigit() or (any(c.isdigit() for c in tok) and not tok[0].isalpha()):
        return "[NUM]"
    # 2. Proper names, acronyms, alphanumeric identifiers (ResNet-50, HIV-1, LSTM, Tor)
    if len(tok) >= 2 and tok.isupper() and any(c.isalpha() for c in tok):
        return "[NAME]"
    if any(c.isdigit() for c in tok):
        return "[NAME]"
    if any(c.isupper() for c in tok[1:]):
        return "[NAME]"
    if not is_sent_start and tok[0].isupper() and tok != "I":
        return "[NAME]"

    # 3. Hyphenated non-generic compounds
    if "-" in low:
        if prev_low in _DETS and not next_is_punct and next_low not in _PREP_CONJ_PUNCT:
            return "[ADJ]"
        tail = low.rsplit("-", 1)[-1]
        if tail.endswith(("ed", "ing", "al", "ic", "ive", "ous", "ful", "less", "able", "ible", "free", "based", "driven", "aware", "specific", "level", "scale", "term", "range", "like", "wise", "bound", "rich", "poor", "starved", "related", "dependent", "sensitive", "resistant")):
            return "[ADJ]"
        return "[N]"

    # 4. Verbs (contextual + morphological)
    if not low.endswith(_NOUN_SUFFIXES):
        if prev_low in _AUX_BE_HAVE and low.endswith(("ed", "ing", "en", "wn", "ht", "pt", "lt")):
            return "[V]"
        if prev_low in _PRE_VERB and not low.endswith(_ADJ_SUFFIXES):
            return "[V]"
        if low.endswith(("ize", "izes", "ized", "izing", "ise", "ises", "ised", "ising", "ify", "ifies", "ified", "ifying")):
            return "[V]"
        if low.endswith("ing"):
            if prev_low in _DET_MOD and not next_is_punct and next_low not in _PREP_CONJ_PUNCT:
                return "[ADJ]"
            return "[V]"
        if low.endswith("ed"):
            if prev_low in _DET_MOD and not next_is_punct and next_low not in _PREP_CONJ_PUNCT:
                return "[ADJ]"
            if next_is_punct or next_low in _PREP_CONJ_PUNCT or next_low in _DETS:
                return "[V]"
            return "[ADJ]"

    # 5. Adjectives (suffixes + pre-nominal position)
    if low not in _NOUN_EXCEPTIONS_ADJ and low.endswith(_ADJ_SUFFIXES):
        return "[ADJ]"
    if prev_low in _DETS and low.endswith(("ar", "er", "est")) and not next_is_punct and next_low not in _PREP_CONJ_PUNCT:
        if low.endswith(("ular", "ear", "iar", "est")):
            return "[ADJ]"

    return "[N]"


def templatize_sentence(text, generic_words):
    """Replace every non-generic, non-function word with a POS slot ([N],[V],[ADJ],[NUM],[NAME]).

    Returns dict: template, kept_words, total_words, kept_share, non_generic_words.
    """
    # Collapse citation expressions first so multi-word citations become a single [NAME] slot
    work = _CITE_NARR_RE.sub("[NAME]", text)
    work = _CITE_PAREN_RE.sub("[NAME]", work)

    raw_parts = _TOKEN_SPLIT_RE.findall(work)
    # Collect word positions for prev/next context
    word_indices = []
    for idx, part in enumerate(raw_parts):
        if part == "[NAME]" or part.lower() in ("e.g.", "i.e.") or any(c.isalnum() for c in part):
            word_indices.append(idx)

    out_parts = list(raw_parts)
    kept_words = 0
    total_words = 0
    non_generic = []

    for pos, idx in enumerate(word_indices):
        tok = raw_parts[idx]
        if tok == "[NAME]":
            total_words += 1
            continue
        if tok.lower() in ("e.g.", "i.e."):
            kept_words += 1
            total_words += 1
            continue

        total_words += 1
        is_sent_start = (pos == 0)
        if not is_sent_start:
            prev_sep = "".join(raw_parts[word_indices[pos - 1] + 1:idx])
            if any(ch in prev_sep for ch in ".?!"):
                is_sent_start = True

        prev_low = raw_parts[word_indices[pos - 1]].lower() if pos > 0 else ""
        if pos + 1 < len(word_indices):
            next_idx = word_indices[pos + 1]
            next_sep = "".join(raw_parts[idx + 1:next_idx])
            next_is_punct = any(ch in next_sep for ch in ",.;:?!)]")
            next_low = raw_parts[next_idx].lower()
        else:
            next_is_punct = True
            next_low = ""

        # Check if proper noun/acronym/number BEFORE checking generic_words
        low = tok.lower()
        is_num_or_proper = (
            tok[0].isdigit()
            or (any(c.isdigit() for c in tok))
            or (len(tok) >= 2 and tok.isupper() and any(c.isalpha() for c in tok))
            or (any(c.isupper() for c in tok[1:]))
            or (not is_sent_start and tok[0].isupper() and tok != "I")
        )
        if not is_num_or_proper and "-" not in tok and "'" not in tok and low in generic_words:
            kept_words += 1
            continue
        # Contractions/possessives: e.g. "author's" -> [N]; "don't" -> keep if base generic
        if not is_num_or_proper and "'" in tok and tok.lower().endswith("'s"):
            base = tok[:-2].lower()
            if base in generic_words:
                kept_words += 1
                continue

        slot = _classify_slot(tok, is_sent_start, prev_low, next_low, next_is_punct)
        out_parts[idx] = slot
        non_generic.append((tok, slot))

    template_str = "".join(out_parts)
    template_str = re.sub(r"\s+", " ", template_str).strip()
    share = round(kept_words / total_words, 3) if total_words else 0.0
    return {
        "template": template_str,
        "kept_words": kept_words,
        "total_words": total_words,
        "kept_share": share,
        "non_generic_words": non_generic,
    }


def _stem(word):
    """Strip one common English suffix so that browsers/browser and attacked/attack match."""
    for suffix, keep in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            if suffix == "es" and word[-3] not in "sxz":
                continue
            if suffix == "s" and word.endswith(("ss", "us", "is")):
                continue
            return word[: len(word) - len(suffix)] + keep
    return word


def query_weights(rows, query):
    """Weight each query word stem by its rarity in the bank (inverse document frequency).

    A stem matches any word that starts with it, so "browser" also matches "browsers".
    Returns {stem: (compiled pattern, weight)}.
    """
    stems = {_stem(w) for w in content_words(query)}
    if not stems:
        return {}
    patterns = {s: re.compile(r"\b" + re.escape(s)) for s in stems}
    df = Counter()
    for r in rows:
        low = r.get("_low")
        if low is None:
            low = r["_low"] = r["text"].lower()
        for s, rx in patterns.items():
            if rx.search(low):
                df[s] += 1
    n = len(rows)
    return {s: (patterns[s], math.log((n + 1) / (df[s] + 1))) for s in stems}


def search_sentences(rows, section=None, function=None, length_class=None, clause=None, skeleton=None, field=None, query="", limit=3,
                     weights=None, filter_pool=True):
    if weights is None:
        weights = query_weights(rows, query)
    q_len = len(alpha_tokens(query)) if query else 0
    if not length_class and q_len >= 5:
        length_class = "S" if q_len <= 19 else ("L" if q_len >= 28 else "M")

    # Fast pre-filter: narrow down if section/function specified
    pool = rows
    if filter_pool and function:
        fn_pool = [r for r in pool if r["function"] == function]
        if fn_pool:
            pool = fn_pool
    if filter_pool and section:
        sec_pool = [r for r in pool if r["section"] == section]
        if len(sec_pool) >= limit * 3:
            pool = sec_pool

    scored = []
    for r in pool:
        score = 0.0
        if section and r["section"] == section:
            score += 4.0
        if function and r["function"] == function:
            score += 5.0
        if field and r["field"] == field:
            score += 3.0
        if length_class and r["length_class"] == length_class:
            score += 3.0
        elif q_len >= 5:
            score += max(0.0, 2.0 - abs(r["words"] - q_len) / 10.0)
        if clause:
            if r["clause_pattern"] == clause:
                score += 3.5
            elif r["clause_pattern"].startswith(clause):
                score += 2.0
        if skeleton and r["skeleton"] == skeleton:
            score += 2.5
        if weights:
            low = r.get("_low") or r["text"].lower()
            matched = [w for rx, w in weights.values() if rx.search(low)]
            if matched:
                # Rare shared words (topic terms) count far more than common ones
                score += min(12.0, 1.2 * sum(matched))
                # Penalty for near-identical texts, to discourage copying
                rw = content_words(r["text"])
                if rw and len(matched) / len(rw) > 0.65:
                    score -= 5.0
        # Prefer varied, non-trivial academic sentences (not tiny fragments or giant run-ons)
        if 10 <= r["words"] <= 38:
            score += 0.3
        scored.append((score, r))

    scored.sort(key=lambda x: (-x[0], x[1]["source"]))
    if field:
        # Same-field sentences first; other fields only fill the remaining places
        scored = [x for x in scored if x[1]["field"] == field] + [x for x in scored if x[1]["field"] != field]

    # Pick diverse results (distinct source papers and distinct opening patterns)
    picked = []
    seen_sources = set()
    seen_openings = Counter()
    for sc, r in scored:
        if r["source"] in seen_sources:
            continue
        if len(picked) < limit and seen_openings[r["opening_pattern"]] >= 2 and len(scored) > limit * 4:
            continue
        picked.append((round(sc, 2), r))
        seen_sources.add(r["source"])
        seen_openings[r["opening_pattern"]] += 1
        if len(picked) >= limit:
            break
    return picked


def search_paragraphs(rows, section=None, moves=None, field=None, query="", limit=3):
    """Return real multi-sentence paragraphs matching move sequence, section, field, and topic."""
    target_moves = [m.strip().lower() for m in (moves or "").split(",") if m.strip()]
    if not target_moves and query:
        sents = [s.strip() for s in SENT_SPLIT_RE.split(query.strip()) if len(alpha_tokens(s)) >= 4]
        target_moves = [infer_move(s, i / max(len(sents) - 1, 1)) for i, s in enumerate(sents)]
    q_words = content_words(query)

    # Group real multi-sentence paragraphs (para_id starting with 'p', not flat 'f')
    paras = defaultdict(list)
    for r in rows:
        if not r["para_id"].startswith("p"):
            continue
        if section and r["section"] != section:
            continue
        if field and r["field"] != field:
            # Keep if we might need fallback later; filter cleanly first
            pass
        paras[r["para_id"]].append(r)

    scored = []
    for pid, sents in paras.items():
        if len(sents) < 3 or len(sents) > 10:
            continue
        sents.sort(key=lambda x: int(x["para_pos"].split("/")[0]))
        first = sents[0]
        p_moves = [s["function"] for s in sents]
        p_rhythm = [s["length_class"] for s in sents]
        p_lens = [s["words"] for s in sents]

        # Check flat runs of 3 within 5 words (penalize flat paragraphs!)
        flat_runs = sum(1 for i in range(len(p_lens) - 2) if max(p_lens[i:i + 3]) - min(p_lens[i:i + 3]) <= 5)

        score = 0.0
        if field and first["field"] == field:
            score += 4.0
        if section and first["section"] == section:
            score += 3.0
        # Reward rhythm variety (has both S and L and 0 flat runs)
        if "S" in p_rhythm and "L" in p_rhythm:
            score += 2.0
        if flat_runs == 0:
            score += 1.5
        else:
            score -= flat_runs * 1.5

        if target_moves:
            # Move-set overlap + ordered prefix/bigram match + length match
            t_set, p_set = set(target_moves), set(p_moves)
            jacc = len(t_set & p_set) / max(len(t_set | p_set), 1)
            score += jacc * 6.0
            # Order match on bigrams
            t_bi = set(zip(target_moves, target_moves[1:]))
            p_bi = set(zip(p_moves, p_moves[1:]))
            if t_bi:
                score += (len(t_bi & p_bi) / len(t_bi)) * 4.0
            score -= abs(len(sents) - len(target_moves)) * 0.6

        if q_words:
            pw = content_words(" ".join(s["text"] for s in sents))
            score += min(5.0, len(q_words & pw) * 1.2)

        scored.append((score, pid, sents, "-".join(p_rhythm), flat_runs))

    scored.sort(key=lambda x: (-x[0], x[1]))
    picked = []
    seen_src = set()
    for sc, pid, sents, rhy, flat in scored:
        src = sents[0]["source"]
        if src in seen_src:
            continue
        picked.append((round(sc, 2), pid, sents, rhy, flat))
        seen_src.add(src)
        if len(picked) >= limit:
            break
    return picked


def check_text_against_bank(text, rows, generic_frames, min_run=6):
    """Enforce Rule 7: find every run of >=6 words shared with the bank that is NOT a generic frame."""
    doc_toks = alpha_tokens(text)
    if len(doc_toks) < min_run:
        return []

    # Build index of all 6-grams in the draft (tiny: a draft has ~200-2000 6-grams!)
    draft_6grams = defaultdict(list)
    for i in range(len(doc_toks) - min_run + 1):
        g = " ".join(doc_toks[i:i + min_run])
        draft_6grams[g].append(i)

    # Scan every bank sentence against the draft's 6-gram set (super fast: O(N_bank) hash lookups!)
    violations = []
    seen_spans = set()
    for r in rows:
        btoks = alpha_tokens(r["text"])
        if len(btoks) < min_run:
            continue
        # Quick check for any 6-gram hit
        j = 0
        while j <= len(btoks) - min_run:
            g = " ".join(btoks[j:j + min_run])
            if g in draft_6grams:
                for di in draft_6grams[g]:
                    # Extend match to maximal length
                    k = min_run
                    while di + k < len(doc_toks) and j + k < len(btoks) and doc_toks[di + k] == btoks[j + k]:
                        k += 1
                    run_toks = doc_toks[di:di + k]
                    # Check if ALL constituent 6-grams are generic frames (doc_freq >= 3 in corpus)
                    non_generic = [
                        " ".join(run_toks[m:m + min_run])
                        for m in range(len(run_toks) - min_run + 1)
                        if " ".join(run_toks[m:m + min_run]) not in generic_frames
                    ]
                    if non_generic:
                        phrase = " ".join(run_toks)
                        span_key = (di, di + k, phrase)
                        if span_key not in seen_spans:
                            seen_spans.add(span_key)
                            violations.append({
                                "word_offset": di,
                                "length": k,
                                "shared_run": phrase,
                                "bank_source": r["source"],
                                "bank_license": r["license"],
                                "bank_sentence": r["text"],
                            })
                j += min_run
            else:
                j += 1

    # Collapse overlapping spans on the same draft region, keeping the longest match
    violations.sort(key=lambda x: (x["word_offset"], -x["length"]))
    merged = []
    for v in violations:
        if merged and v["word_offset"] < merged[-1]["word_offset"] + merged[-1]["length"]:
            if v["length"] > merged[-1]["length"]:
                merged[-1] = v
            continue
        merged.append(v)
    return merged


def load_word_choices(path=DEFAULT_WORD_CHOICES):
    """Read references/word-choices.tsv: AI-favored words with plainer choices."""
    table = []
    if not os.path.exists(path):
        return table
    with open(path, encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            cols = line.rstrip("\n").split("\t")
            row = dict(zip(header, cols + [""] * (len(header) - len(cols))))
            row["alternatives"] = [a.strip() for a in row.get("use_instead", "").split(";") if a.strip()]
            table.append(row)
    return table


def phrase_pattern(phrase):
    """Regex source for a lower-cased word or phrase, allowing common endings on its first word (use/uses/used/using)."""
    words = phrase.lower().split()
    w = words[0]
    forms = {w, w + "s", w + "es", w + "ed", w + "d", w + "ing"}
    if w.endswith("e"):
        forms.add(w[:-1] + "ing")
    if w.endswith("y") and len(w) > 2:
        forms |= {w[:-1] + "ies", w[:-1] + "ied"}
    head = "(?:" + "|".join(sorted((re.escape(f) for f in forms), key=len, reverse=True)) + ")"
    return head + "".join(r"\s+" + re.escape(x) for x in words[1:]) + r"\b"


def phrase_regex(phrase):
    return re.compile(r"\b" + phrase_pattern(phrase))


def _topic_scores(rows, text):
    """Score bank rows by the rare words they share with text: {row index: sum of inverse document frequencies}."""
    stems = sorted({_stem(w) for w in content_words(text)}, key=len, reverse=True)
    if not stems:
        return {}
    rx = re.compile(r"\b(" + "|".join(re.escape(s) for s in stems) + ")")
    found = {}
    df = Counter()
    for i, r in enumerate(rows):
        got = set(rx.findall(r["_low"]))
        if got:
            found[i] = got
            df.update(got)
    n = len(rows)
    idf = {s: math.log((n + 1) / (df[s] + 1)) for s in stems}
    return {i: sum(idf[s] for s in got) for i, got in found.items()}


def word_choices(rows, text, table, section=None, field=None, max_words=12):
    """For each AI-favored word in text (in order), rate it and its plainer choices in the bank, with one original example per choice.

    Rates are sentences per 1,000 bank sentences. Examples prefer sentences that share the text's
    other rare words, the same neighbouring word ("we use" for "we leverage"), the same field and
    section, and 12 to 30 words. No example is shown twice.
    """
    low_text = (text or "").lower()
    hits = []
    for entry in table:
        rx = phrase_regex(entry["word"])
        m = rx.search(low_text)
        if m:
            hits.append((m.start(), m.end(), entry, rx))
    if not hits:
        return []
    hits.sort(key=lambda h: h[0])
    hits = hits[:max_words]
    for r in rows:
        if "_low" not in r:
            r["_low"] = r["text"].lower()
    topic_text = low_text
    for _, _, _, rx in hits:
        topic_text = rx.sub(" ", topic_text)
    topic = _topic_scores(rows, topic_text)
    n = len(rows) or 1
    used = set()
    out = []
    for start, end, entry, rx in hits:
        before = re.findall(r"[a-z]+", low_text[:start])[-1:]
        after = re.findall(r"[a-z]+", low_text[end:])[:1]
        word_count = sum(1 for r in rows if rx.search(r["_low"]))
        choices = []
        for alt in entry["alternatives"]:
            if alt.startswith("("):
                choices.append({"choice": "cut", "rate": None, "example": None})
                continue
            pat = phrase_pattern(alt)
            arx = re.compile(r"\b" + pat)
            prev_rx = re.compile(r"\b" + re.escape(before[0]) + r"\s+" + pat) if before else None
            next_rx = re.compile(r"\b" + pat + r"\s+" + re.escape(after[0]) + r"\b") if after else None
            best = None
            count = 0
            for i, r in enumerate(rows):
                low = r["_low"]
                if not arx.search(low):
                    continue
                count += 1
                if r["text"] in used or rx.search(low):
                    continue
                sc = min(6.0, 0.5 * topic.get(i, 0.0))
                if field and r["field"] == field:
                    sc += 3.0
                if section and r["section"] == section:
                    sc += 1.0
                if 12 <= r["words"] <= 30:
                    sc += 1.0
                if prev_rx and prev_rx.search(low):
                    sc += 2.5
                if next_rx and next_rx.search(low):
                    sc += 1.5
                key = (sc, -abs(r["words"] - 20), r["source"])
                if best is None or key > best[0]:
                    best = (key, r)
            ex = None
            if best:
                b = best[1]
                used.add(b["text"])
                ex = {k: b[k] for k in ("text", "source", "license", "section", "field")}
            choices.append({"choice": alt, "rate": round(1000.0 * count / n, 1), "example": ex})
        choices.sort(key=lambda c: (c["rate"] is None, -(c["rate"] or 0)))
        out.append({
            "word": entry["word"], "rate": round(1000.0 * word_count / n, 1),
            "evidence": entry.get("evidence", ""), "note": entry.get("note", ""), "choices": choices,
        })
    return out


def online_query_words(rows, text, generic_words=None, avoid=None, max_words=8):
    """Choose the words that --online sends: topic words that already occur in the bank, most topical first.

    Numbers and whole sentences are never sent, and neither is any word found in fewer than two bank
    sentences (often a new or unpublished name). AI-favored words in `avoid` are skipped. Words outside
    `generic_words` come first, rarest first; general academic words only fill the remaining places.
    Returns (words, withheld).
    """
    avoid = avoid or set()
    cands = []
    for w in alpha_tokens(text):
        if len(w) >= 3 and w not in STOPWORDS and w not in avoid and w not in cands:
            cands.append(w)
    if not cands:
        return [], []
    rx = re.compile(r"\b(" + "|".join(re.escape(w) for w in cands) + r")\b")
    df = Counter()
    for r in rows:
        low = r.get("_low")
        if low is None:
            low = r["_low"] = r["text"].lower()
        for w in set(rx.findall(low)):
            df[w] += 1
    generic = generic_words or set()
    # Halves of hyphenated words ("third", "party" in "third-party") mislead title searches: send them last
    standalone = set(alpha_tokens(re.sub(r"\b[A-Za-z]+(?:-[A-Za-z]+)+\b", " ", text)))
    halves = {w for w in cands if w not in standalone}
    known = [w for w in cands if df[w] >= 2]
    topic = sorted((w for w in known if w not in generic and w not in halves), key=lambda w: df[w])
    general = sorted((w for w in known if w in generic and w not in halves), key=lambda w: df[w])
    last = sorted((w for w in known if w in halves), key=lambda w: df[w])
    words = (topic + general + last)[:max_words]
    idf = {w: math.log((len(rows) + 1) / (df[w] + 1)) for w in words}
    return words, [w for w in cands if df[w] < 2], idf, [w for w in topic if w in words]


# One general word per field, added to online searches so papers from the right field rank first
FIELD_HINTS = {"security": "security", "se_pl": "software", "ml": "learning", "systems_data": "systems", "hci": "users"}


def on_topic(paper, words, idf, topic):
    """True when a paper's title and abstract carry the sentence's topic.

    With topic words, it needs two of them (one if there is only one) and a quarter of the sent words'
    weight (rarity in the bank). With none, it needs a third of the weight.
    """
    low = (paper["title"] + " " + paper["abstract"]).lower()
    found = set()
    for w in words:
        prefix = w[:-3] if w.endswith("ies") and len(w) > 6 else _stem(w)
        if re.search(r"\b" + re.escape(prefix), low):
            found.add(w)
    total = sum(idf[w] for w in words) or 1.0
    share = sum(idf[w] for w in found) / total
    if topic:
        return len(found & set(topic)) >= min(2, len(topic)) and share >= 0.25
    return share >= 0.34


def online_rows(papers, field=None):
    """Split online abstracts into sentence rows shaped like bank rows (section 'abstract')."""
    rows = []
    for p in papers:
        sents = [x.strip() for x in SENT_SPLIT_RE.split(p["abstract"]) if x.strip()]
        last = max(1, len(sents) - 1)
        for i, sent in enumerate(sents):
            sent = STRUCT_LABEL_RE.sub("", sent)
            n = len(sent.split())
            if n < 8 or n > 45 or not sent[:1].isupper() or not sent.endswith((".", "?", "!")) or JUNK_RE.search(sent):
                continue
            venue = f"{p['venue']}, " if p["venue"] else ""
            rows.append({
                "text": sent, "section": "abstract", "function": infer_move(sent, i / last),
                "length_class": "S" if n <= 19 else ("L" if n >= 28 else "M"), "words": n,
                "clause_pattern": "", "opening_pattern": " ".join(sent.lower().split()[:2]), "skeleton": "",
                "field": field or "", "year": str(p["year"]), "para_id": "", "para_pos": "",
                "source": f"{p['id']} ({venue}{p['year']})", "license": "online: give the link",
                "url": p["url"], "title": p["title"], "origin": "online",
            })
    return rows


def run_online(rows, qtext, args, weights, gwords):
    """Search papers published before args.before online. Returns (picked, info)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import online_refs  # loaded only with --online

    avoid = {e["word"].lower() for e in load_word_choices(args.word_choices) if " " not in e["word"]}
    words, withheld, idf, topic = online_query_words(rows, qtext, generic_words=gwords, avoid=avoid)
    sent = list(words)
    hint = FIELD_HINTS.get(args.field or "")
    if words and hint and hint not in sent:
        sent.insert(min(2, len(sent)), hint)
    info = {"sent": sent, "withheld": withheld, "before": args.before, "sources": []}
    if not words:
        info["sources"] = ["nothing sent: no topic words found in the bank"]
        return [], info
    sources = args.online_sources.split(",") if args.online_sources else None
    papers, info["sources"] = online_refs.fetch_papers(sent, before=args.before, field=args.field,
                                                        sources=sources, timeout=args.online_timeout)
    kept = [p for p in papers if on_topic(p, words, idf, topic)]
    if papers:
        info["sources"].append(f"on topic {len(kept)} of {len(papers)} papers")
    orows = online_rows(kept, field=args.field)
    if not orows:
        return [], info
    picked = search_sentences(orows, section=args.section, function=args.function, length_class=args.length,
                              query=qtext, limit=args.limit, weights=weights, filter_pool=False)
    return picked, info


def print_sentence(idx, sc, r, template, gwords):
    if r.get("origin") == "online":
        print(f"[{idx}] online | {r['function']} | {r['length_class']} ({r['words']}w) | {r['year']}")
    else:
        print(f"[{idx}] {r['section']} | {r['function']} | {r['length_class']} ({r['words']}w) | {r['clause_pattern']} | {r['skeleton']} | {r['field']}")
    print(f"    {r['text']}")
    if template:
        t = templatize_sentence(r["text"], gwords)
        print(f"    template ({t['kept_words']}/{t['total_words']} kept, {t['kept_share']*100:.0f}%): {t['template']}")
    print(f"    source: {r['source']} [{r['license']}] (score {sc})")
    if r.get("url"):
        print(f"    link: {r['url']}")


def read_input_or_text(val):
    if not val:
        return ""
    if val == "-":
        return sys.stdin.read()
    if os.path.exists(val) and os.path.isfile(val):
        return open(val, encoding="utf-8").read()
    return val


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?", default="", help="draft sentence, paragraph, or file path")
    ap.add_argument("--section", help="section: abstract, introduction, related_work, method, results, discussion, conclusion, grant")
    ap.add_argument("--function", help="function: background, gap, aim, method, result, comparison, limitation, implication, future_work, definition, transition, prior_work")
    ap.add_argument("--length", choices=["S", "M", "L"], help="length class (S<=19, M=20..27, L>=28 words)")
    ap.add_argument("--clause", help="clause pattern prefix, e.g. simple, complex:advcl_front, complex:relcl, compound")
    ap.add_argument("--skeleton", help="dependency skeleton, e.g. SUBJ+V+OBJ+PP")
    ap.add_argument("--field", help="field: ml, nlp_vision, security, se_pl, systems_data, hci, life_med, phys_soc, grant")
    ap.add_argument("-n", "--limit", type=int, default=3, help="number of results to print (default: 3)")
    ap.add_argument("--paragraph", action="store_true", help="return real multi-sentence model paragraphs")
    ap.add_argument("--moves", help="comma-separated move sequence for --paragraph (e.g. background,gap,aim,method,result)")
    ap.add_argument("--check", metavar="FILE", help="check FILE (or - for stdin) for non-generic 6+ word runs shared with the bank (Rule 7)")
    ap.add_argument("--bank", default=DEFAULT_BANK, help="path to exemplars.tsv.gz")
    ap.add_argument("--frames", default=DEFAULT_FRAMES, help="path to generic-frames.tsv.gz")
    ap.add_argument("--generic-words", default=DEFAULT_GENERIC_WORDS, help="path to generic-words.txt (used with --template)")
    ap.add_argument("--template", action="store_true", help="print each returned sentence with non-generic words replaced by POS slots and share kept")
    ap.add_argument("--words", action="store_true", help="for AI-favored words in the query text, suggest plainer words with one original example each")
    ap.add_argument("--word-choices", default=DEFAULT_WORD_CHOICES, help="path to word-choices.tsv (used with --words)")
    ap.add_argument("--stats", action="store_true", help="print bank statistics")
    ap.add_argument("--json", action="store_true", help="print JSON output")
    ap.add_argument("--online", action="store_true", help="also search papers published before --before online "
                    "(Crossref, Europe PMC, arXiv, OpenAlex); sends at most eight topic words found in the bank, never numbers or the sentence")
    ap.add_argument("--before", type=int, default=2022, help="with --online: keep papers published before this year (default 2022)")
    ap.add_argument("--online-sources", help="with --online: comma-separated crossref,europepmc,arxiv,openalex (default depends on --field)")
    ap.add_argument("--online-timeout", type=float, default=15.0, help="with --online: seconds to wait for each source (default 15)")
    args = ap.parse_args(argv)

    rows = load_bank(args.bank)
    gwords = load_generic_words(args.generic_words) if (args.template or args.online) else None
    if args.online and (args.stats or args.check or args.words or args.paragraph):
        print("note: --online works with sentence search only; this search uses the bank alone.", file=sys.stderr)

    if args.stats:
        st = {
            "total_sentences": len(rows),
            "by_section": dict(Counter(r["section"] for r in rows).most_common()),
            "by_function": dict(Counter(r["function"] for r in rows).most_common()),
            "by_field": dict(Counter(r["field"] for r in rows).most_common()),
            "by_length": dict(Counter(r["length_class"] for r in rows).most_common()),
            "by_license": dict(Counter(r["license"] for r in rows).most_common()),
            "real_paragraphs": len({r["para_id"] for r in rows if r["para_id"].startswith("p")}),
        }
        if args.json:
            print(json.dumps(st, indent=1))
        else:
            print(f"Model-sentence bank: {st['total_sentences']:,} sentences ({st['real_paragraphs']:,} real paragraphs)")
            for k in ("by_section", "by_function", "by_field", "by_length", "by_license"):
                print(f"  {k}: " + ", ".join(f"{a}={b}" for a, b in st[k].items()))
        return 0

    if args.check:
        text = read_input_or_text(args.check)
        frames = load_generic_frames(args.frames)
        viols = check_text_against_bank(text, rows, frames, min_run=6)
        if args.json:
            print(json.dumps({"violations": viols, "clean": len(viols) == 0}, indent=1))
        else:
            if not viols:
                print(f"check: OK (0 non-generic 6+ word runs shared with {len(rows):,} bank sentences)")
            else:
                print(f"check: {len(viols)} violation(s) of Rule 7 (6+ word non-generic run shared with bank):")
                for v in viols:
                    print(f"  [word {v['word_offset']}, len {v['length']}] \"{v['shared_run']}\"")
                    print(f"    source: {v['bank_source']} [{v['bank_license']}]")
                    print(f"    model:  {v['bank_sentence']}")
        return 1 if viols else 0

    qtext = read_input_or_text(args.query)
    if args.words:
        res = word_choices(rows, qtext, load_word_choices(args.word_choices), section=args.section, field=args.field)
        if args.json:
            print(json.dumps(res, indent=1))
            return 0
        if not res:
            print("No AI-favored words from word-choices.tsv found.")
            return 0
        print(f"Word choices. Rate = sentences per 1,000 of {len(rows):,} pre-2020 published sentences.")
        for item in res:
            print(f"- {item['word']} (rate {item['rate']}; {item['evidence']})")
            if item["note"]:
                print(f"    note: {item['note']}")
            for c in item["choices"]:
                if c["rate"] is None:
                    print("    or cut it")
                elif c["example"]:
                    print(f"    {c['choice']} (rate {c['rate']}): {c['example']['text']}")
                    print(f"        source: {c['example']['source']} [{c['example']['license']}]")
                else:
                    print(f"    {c['choice']} (rate {c['rate']}): no example in the bank")
        return 0
    if args.paragraph:
        res = search_paragraphs(rows, section=args.section, moves=args.moves, field=args.field, query=qtext, limit=args.limit)
        if args.json:
            out_json = []
            for sc, pid, sents, rhy, flat in res:
                sent_objs = []
                for s in sents:
                    so = dict(s)
                    if args.template:
                        t = templatize_sentence(s["text"], gwords)
                        so["template"] = t["template"]
                        so["kept_words"] = t["kept_words"]
                        so["total_words"] = t["total_words"]
                        so["kept_share"] = t["kept_share"]
                    sent_objs.append(so)
                out_json.append({
                    "score": sc, "para_id": pid, "rhythm": rhy, "flat_runs": flat,
                    "source": sents[0]["source"], "license": sents[0]["license"],
                    "section": sents[0]["section"], "field": sents[0]["field"],
                    "moves": [s["function"] for s in sents], "sentences": sent_objs,
                })
            print(json.dumps(out_json, indent=1))
        else:
            if not res:
                print("No matching model paragraphs found.")
                return 0
            for idx, (sc, pid, sents, rhy, flat) in enumerate(res, 1):
                h = sents[0]
                moves_str = " -> ".join(s["function"] for s in sents)
                print(f"[{idx}] {h['section']} | {h['field']} | rhythm {rhy} (flat {flat}) | moves: {moves_str}")
                print(f"    source: {h['source']} [{h['license']}] (score {sc})")
                for s in sents:
                    print(f"    - ({s['function']}, {s['length_class']}/{s['words']}w, {s['clause_pattern']}) {s['text']}")
                    if args.template:
                        t = templatize_sentence(s["text"], gwords)
                        print(f"      template ({t['kept_words']}/{t['total_words']} kept, {t['kept_share']*100:.0f}%): {t['template']}")
                print()
        return 0

    weights = query_weights(rows, qtext)
    res = search_sentences(
        rows, section=args.section, function=args.function, length_class=args.length,
        clause=args.clause, skeleton=args.skeleton, field=args.field, query=qtext, limit=args.limit, weights=weights,
    )
    online_res, online_info = [], None
    if args.online:
        online_res, online_info = run_online(rows, qtext, args, weights, gwords)
    if args.json:
        out_json = []
        for origin, group in (("bank", res), ("online", online_res)):
            for sc, r in group:
                obj = {"score": sc, "origin": origin, **{k: v for k, v in r.items() if not k.startswith("_")}}
                if args.template:
                    t = templatize_sentence(r["text"], gwords)
                    obj.update(template=t["template"], kept_words=t["kept_words"],
                               total_words=t["total_words"], kept_share=t["kept_share"])
                out_json.append(obj)
        print(json.dumps(out_json, indent=1))
        if online_info:
            print(json.dumps({"online_query": online_info}), file=sys.stderr)
        return 0
    if not args.online:
        if not res:
            print("No matching model sentences found.")
        for idx, (sc, r) in enumerate(res, 1):
            print_sentence(idx, sc, r, args.template, gwords)
        return 0
    print("Bank (offline):" if res else "Bank (offline): no matching sentences.")
    for idx, (sc, r) in enumerate(res, 1):
        print_sentence(idx, sc, r, args.template, gwords)
    sent = " ".join(online_info["sent"]) or "nothing"
    withheld = f"; not sent: {', '.join(online_info['withheld'])}" if online_info["withheld"] else ""
    print(f"\nOnline (papers published before {online_info['before']}; sent: {sent}{withheld}; "
          f"sources: {', '.join(online_info['sources'])}):")
    if not online_res:
        print("    No online sentences found. Use the bank results.")
    for idx, (sc, r) in enumerate(online_res, len(res) + 1):
        print_sentence(idx, sc, r, args.template, gwords)
    return 0


if __name__ == "__main__":
    sys.exit(main())
