#!/usr/bin/env python3
"""Build references/generic-words.txt from the 2010-2019 corpus (Follow-up 2, step 1).

Definition:
  - Standard English closed-class function words (determiners, pronouns, prepositions,
    conjunctions, auxiliaries/modals, negators, wh-words, quantifiers, discourse particles).
  - Plus every lowercase alphabetic word occurring in at least 1% of papers in at least
    6 of the 8 disciplinary venue groups (ml, nlp_vision, security, se_pl, systems_data,
    hci, life_med, phys_soc) in the 2010-2019 corpus.

Usage:
  python3 research/build_generic_words.py
"""
import csv
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "research", "corpus", "manifest.csv")
PAPERS_DIR = os.path.join(ROOT, "research", "corpus", "cache", "papers")
OUT_PATH = os.path.join(ROOT, "references", "generic-words.txt")

VENUE_GROUPS = (
    "ml", "nlp_vision", "security", "se_pl",
    "systems_data", "hci", "life_med", "phys_soc",
)

# Standard closed-class English function words (articles, determiners, pronouns,
# prepositions, conjunctions, auxiliaries/modals, wh-words, quantifiers, negators,
# and core discourse/logical connectives).
FUNCTION_WORDS = {
    # Articles & determiners
    "a", "an", "the", "this", "that", "these", "those", "such", "each", "every",
    "either", "neither", "both", "all", "any", "some", "no", "none", "other",
    "another", "same", "own", "what", "which", "whose", "whatever", "whichever",
    # Pronouns
    "i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves",
    "you", "your", "yours", "yourself", "yourselves",
    "he", "him", "his", "himself", "she", "her", "hers", "herself",
    "it", "its", "itself", "they", "them", "their", "theirs", "themselves",
    "who", "whom", "whoever", "one", "ones", "oneself",
    "someone", "somebody", "something", "anyone", "anybody", "anything",
    "everyone", "everybody", "everything", "nobody", "nothing",
    # Prepositions
    "of", "to", "in", "on", "at", "by", "for", "with", "from", "as", "into",
    "onto", "upon", "over", "under", "underneath", "between", "among", "amongst",
    "through", "throughout", "during", "before", "after", "about", "above",
    "below", "beneath", "beside", "besides", "beyond", "near", "up", "down",
    "out", "off", "within", "without", "against", "toward", "towards", "across",
    "along", "around", "behind", "via", "per", "despite", "except", "until",
    "till", "since", "than", "unlike", "versus", "regarding", "concerning",
    # Conjunctions & subordinators
    "and", "or", "but", "nor", "yet", "so", "for", "because", "although", "though",
    "while", "whereas", "if", "unless", "whether", "when", "whenever", "where",
    "wherever", "once", "why", "how",
    # Auxiliaries & modals
    "be", "am", "is", "are", "was", "were", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing", "done",
    "can", "could", "may", "might", "must", "shall", "should", "will", "would",
    # Negators, quantifiers, degree/discourse function words
    "not", "never", "always", "often", "sometimes", "usually", "seldom", "rarely",
    "few", "fewer", "fewest", "many", "much", "more", "most", "less", "least",
    "several", "enough", "too", "very", "quite", "rather", "almost", "nearly",
    "only", "just", "even", "also", "still", "already", "yet", "again", "ever",
    "here", "there", "then", "now", "thus", "therefore", "hence", "however",
    "moreover", "furthermore", "nevertheless", "nonetheless", "instead", "otherwise",
    "indeed", "accordingly", "consequently", "similarly", "likewise", "namely",
    "meanwhile", "thereby", "wherein", "whereby", "thereof", "therein",
    "first", "second", "third", "finally", "next", "last", "respectively",
}

WORD_RE = re.compile(r"[a-z]+")


def main():
    manifest = list(csv.DictReader(open(MANIFEST, encoding="utf-8")))
    group_docs = Counter()
    group_word_df = defaultdict(Counter)

    for row in manifest:
        grp = row["group"]
        if grp not in VENUE_GROUPS:
            continue
        rid = row["id"]
        secs = [s for s in row["sections"].split(";") if s and s != "arxiv_abstract"]
        toks = set()
        for sec in secs:
            p = os.path.join(PAPERS_DIR, rid, f"{sec}.txt")
            if os.path.exists(p):
                txt = open(p, encoding="utf-8").read().lower()
                toks.update(WORD_RE.findall(txt))
        if not toks:
            continue
        group_docs[grp] += 1
        for w in toks:
            if len(w) == 1 and w not in ("a", "i"):
                continue
            group_word_df[grp][w] += 1

    # Check every candidate word across all 8 venue groups
    all_words = set()
    for g in VENUE_GROUPS:
        all_words.update(group_word_df[g].keys())

    min_rate = 0.01
    min_groups = 6
    corpus_generic = set()
    word_groups_hit = {}

    for w in all_words:
        hits = sum(
            1 for g in VENUE_GROUPS
            if group_docs[g] > 0 and (group_word_df[g][w] / group_docs[g]) >= min_rate
        )
        if hits >= min_groups:
            corpus_generic.add(w)
            word_groups_hit[w] = hits

    # Remove tokenization fragments, citation/figure abbreviations, and proper names
    exclude_junk = {
        "ii", "iii", "iv", "vi", "vii", "viii", "ix", "xi", "xii",
        "al", "et", "fig", "eq", "sec", "tab", "ref",
        "ad", "co", "de", "re",
        "google", "github", "internet",
    }
    corpus_generic -= exclude_junk

    combined = sorted(FUNCTION_WORDS | corpus_generic)
    only_fn = sorted(FUNCTION_WORDS - corpus_generic)
    only_corpus = sorted(corpus_generic - FUNCTION_WORDS)

    with open(OUT_PATH, "w", encoding="utf-8") as fh:
        fh.write("# Generic academic and function words for template mode\n")
        fh.write(f"# Source: 2010-2019 corpus ({sum(group_docs.values()):,} papers across 8 venue groups)\n")
        fh.write(f"# Threshold: >= {min_rate*100:.0f}% of papers in >= {min_groups} of 8 venue groups, plus closed-class function words\n")
        fh.write(f"# Counts: {len(combined):,} total ({len(FUNCTION_WORDS)} function words; {len(corpus_generic):,} corpus words; {len(only_corpus):,} corpus-only additions)\n")
        for w in combined:
            fh.write(w + "\n")

    print(f"Scanned {sum(group_docs.values()):,} papers across 8 venue groups:")
    for g in VENUE_GROUPS:
        print(f"  {g:14s}: {group_docs[g]:5d} papers (1% threshold = {group_docs[g]*min_rate:.1f} papers)")
    print(f"\nThreshold: >= 1% of papers in >= 6 of 8 venue groups")
    print(f"  Function words:          {len(FUNCTION_WORDS):,}")
    print(f"  Corpus >=1% in >=6/8:    {len(corpus_generic):,}")
    print(f"  Function-only (rare):    {len(only_fn):,} (e.g. {only_fn[:15]})")
    print(f"  Corpus-only additions:   {len(only_corpus):,}")
    print(f"  TOTAL generic-words.txt: {len(combined):,}")
    print(f"Saved to {OUT_PATH}")
    # Sample borderline words (hit exactly 6/8 groups) for sanity inspection
    borderline = sorted([w for w, h in word_groups_hit.items() if h == 6 and w not in FUNCTION_WORDS])
    print(f"  Sample words hitting exactly 6/8 groups ({len(borderline)} total): {borderline[:40]}")
    print(f"  Sample words hitting 8/8 groups: {sorted([w for w, h in word_groups_hit.items() if h == 8 and w not in FUNCTION_WORDS])[:40]}")


if __name__ == "__main__":
    main()
