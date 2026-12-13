#!/usr/bin/env python3
"""Comprehensive corpus & linguistic analysis for Write Like 2021 (Phase 4).

Compares:
  1. Human 2010-2019 corpus (overall, by field/group, by section, by region)
  2. Matched AI texts (overall, by generator, by prompt style, by section, and within-pair diffs)
  3. 2025-2026 LLM-era population vs 2010-2019 same-venue baselines (+ disclosed LLM-editing subset)
  4. Eval AI drafts (eval/samples + eval/heldout/samples)
  5. Rewrites in eval/outputs (ours and three competing humanizer skills)

Uses scripts/scan.py for tell/modifier/sentence helpers and spaCy (en_core_web_sm in research/.venv)
for POS, dependency parses, clauses, noun phrases, verb-prep/verb-obj pairs, and sentence skeletons.

Usage:
  research/.venv/bin/python research/analyze.py
"""
import concurrent.futures
import csv
import json
import math
import os
import random
import re
import statistics
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import scan  # noqa: E402

CORPUS_DIR = os.path.join(ROOT, "research", "corpus")
PAPERS_DIR = os.path.join(CORPUS_DIR, "cache", "papers")
LLM_DIR = os.path.join(CORPUS_DIR, "cache", "llm_era")
LLM_PAPERS_DIR = os.path.join(LLM_DIR, "papers")
CONTRAST_DIR = os.path.join(ROOT, "research", "contrast")
OUT_JSON = os.path.join(CORPUS_DIR, "cache", "analysis_results.json")

# ---------------------------------------------------------------------------
# Curated slot-based Academic Phrasebank frames across all 12 target sections
# (built from the University of Manchester Academic Phrasebank, 2015 edition)
# ---------------------------------------------------------------------------
PHRASEBANK_PATTERNS = {
    "introducing_work": [
        ("in recent years", r"\bin recent years\b"),
        ("plays a [ADJ] role in", r"\bplays? an? (?:\w+ )?role in\b"),
        ("is an important/key/central aspect of", r"\b(?:is|are) an? (?:important|key|central|fundamental|essential|major|critical) (?:aspect|part|component|feature|property|challenge|problem) of\b"),
        ("has received/attracted [ADJ] attention", r"\b(?:has|have) (?:received|attracted|gained|garnered|drawn) (?:\w+ ){0,2}(?:attention|interest)\b"),
        ("a growing body of [research/work/literature]", r"\ba growing (?:body|number) of (?:research|work|studies|literature|evidence)\b"),
        ("is a [ADJ] problem/challenge in", r"\b(?:is|remains?) an? (?:classic|central|fundamental|open|challenging|major|important|key|long-standing) (?:problem|challenge|question|issue) in\b"),
        ("little is known about", r"\blittle is known about\b"),
        ("remains [ADV] unexplored/unclear/challenging", r"\bremains? (?:largely |still |relatively |poorly )?(?:unexplored|underexplored|unclear|unknown|poorly understood|challenging|an open (?:question|problem|challenge))\b"),
        ("in this paper/study/work, we", r"\bin this (?:paper|study|work|article),? we\b"),
        ("the aim/goal/purpose of this [study/paper] is to", r"\bthe (?:aim|goal|purpose|objective) of this (?:paper|study|work|article) is to\b"),
        ("we address/tackle this problem/challenge by", r"\bwe (?:address|tackle|solve|overcome) this (?:problem|challenge|limitation|issue|gap) by\b"),
        ("to bridge/address this gap", r"\bto (?:bridge|fill|close|address) (?:this|these|the) (?:gap|gaps|void)\b"),
        ("the remainder/rest of this paper is organized", r"\bthe (?:remainder|rest) of (?:this|the) (?:paper|article) is (?:organi[sz]ed|structured)\b"),
    ],
    "referring_to_sources": [
        ("previous/prior studies/work have shown/demonstrated", r"\b(?:previous|prior|earlier|recent) (?:studies|work|works|research|approaches|methods) (?:has|have) (?:shown|demonstrated|found|reported|suggested|proposed|investigated|studied|explored)\b"),
        ("it has been shown/demonstrated/reported that", r"\bit has been (?:shown|demonstrated|reported|observed|found|suggested|argued|established) that\b"),
        ("X et al. showed/found/proposed/demonstrated", r"\bet al\.?(?:\s*\[\d[^\]]*\]|\s*\(\d{4}[a-z]?\))?\s+(?:showed|found|proposed|introduced|demonstrated|reported|observed|argued|developed|presented|used|studied)\b"),
        ("as shown/described/proposed by/in", r"\bas (?:shown|demonstrated|described|proposed|reported|noted|discussed) (?:by|in)\b"),
        ("in line/agreement/accordance with", r"\bin (?:line|agreement|accordance) with\b"),
        ("consistent with [previous/prior]", r"\bconsistent with (?:previous|prior|earlier|recent|existing|the)\b"),
        ("building on/upon [prior/previous/this]", r"\bbuild(?:s|ing)? (?:on|upon) (?:previous|prior|earlier|recent|existing|this|these)\b"),
        ("a number of studies/authors have", r"\ba (?:number|variety) of (?:studies|authors|researchers|works|approaches) have\b"),
        ("has been widely studied/used/investigated", r"\b(?:has|have) been (?:widely|extensively|thoroughly|broadly) (?:studied|used|investigated|explored|applied|adopted)\b"),
        ("to the best of our knowledge", r"\bto the best of our knowledge\b"),
    ],
    "describing_methods": [
        ("we use/used [X] to", r"\bwe (?:use|used|employ|employed|apply|applied) [^.;]{2,60}? to\b"),
        ("was/were performed/conducted/carried out", r"\b(?:was|were) (?:performed|conducted|carried out|executed|implemented|computed|calculated|measured|evaluated)\b"),
        ("to evaluate/assess/test/measure [X], we", r"\bto (?:evaluate|assess|test|measure|validate|verify|investigate|determine|examine) [^.;]{2,70}?, we\b"),
        ("based on [X]", r"\bbased on\b"),
        ("in order to", r"\bin order to\b"),
        ("following [the] [method/procedure/protocol]", r"\bfollowing (?:the )?(?:method|procedure|protocol|approach|setup|methodology|design)\b"),
        ("data were collected/analyzed/obtained", r"\bdata (?:were|was) (?:collected|analy[sz]ed|obtained|gathered|processed|recorded|normalized)\b"),
        ("we consider/define/formulate", r"\bwe (?:consider|define|formulate|model|represent|construct|design|develop)\b"),
        ("is/are defined as", r"\b(?:is|are) defined as\b"),
        ("for each [X], we", r"\bfor each [^.;]{2,45}?, we\b"),
    ],
    "reporting_results": [
        ("Table/Figure N shows/illustrates/presents", r"\b(?:table|fig(?:ure)?\.?)\s*\d+[a-z]?\s+(?:shows?|illustrates?|presents?|summarizes?|displays?|compares?|depicts?|demonstrates?|reports?)\b"),
        ("as shown in Table/Figure N", r"\bas (?:shown|illustrated|seen|depicted|presented|summarized|reported) in (?:table|fig(?:ure)?\.?)\s*\d+"),
        ("our results/experiments show/indicate/demonstrate", r"\b(?:our|the) (?:results?|experiments?|findings|analysis|evaluation) (?:show|shows|indicate|indicates|demonstrate|demonstrates|reveal|reveals|confirm|confirms|suggest|suggests)\b"),
        ("we observe/found that", r"\bwe (?:observe|observed|find|found|see|saw|note|noted) that\b"),
        ("outperforms [X] by", r"\boutperform(?:s|ed|ing)? [^.;]{1,50}? by\b"),
        ("compared to/with [X]", r"\bcompared (?:to|with)\b"),
        ("there was a significant/no significant difference", r"\bthere (?:was|were|is|are) (?:a |no )?(?:statistically )?significant (?:difference|effect|increase|decrease|reduction|improvement|correlation|association)\b"),
        ("was/were significantly higher/lower/greater", r"\b(?:was|were|is|are) significantly (?:higher|lower|greater|smaller|larger|faster|better|more|less)\b"),
        ("achieves an [metric] of", r"\bachiev(?:e|es|ed|ing) an? [^.;]{1,40}? of\b"),
        ("on average", r"\bon average\b"),
    ],
    "discussing_findings": [
        ("these results/findings suggest/indicate that", r"\bthese (?:results?|findings|observations|data) (?:suggest|indicate|show|demonstrate|imply|confirm|support)\b"),
        ("one possible explanation is that", r"\bone (?:possible|plausible|likely|potential) (?:explanation|reason|interpretation) (?:for this )?is\b"),
        ("this may be due to / explained by", r"\bthis (?:may|might|could|can) be (?:due to|explained by|attributed to|caused by|because)\b"),
        ("contrary to [our] expectations", r"\bcontrary to (?:our |previous |prior )?(?:expectations?|predictions?|prior|previous)\b"),
        ("taken together, these results", r"\btaken together,?\s+(?:these|our)\b"),
        ("a possible/major/key limitation of", r"\ba (?:possible|potential|major|main|key|important|notable) limitation of\b"),
        ("our study/work has [several] limitations", r"\b(?:our|this) (?:study|work|analysis|approach|method) has (?:several|some|a few|certain|important)?\s*limitations\b"),
        ("we cannot rule out", r"\bwe cannot (?:rule out|exclude)\b"),
        ("this highlights/underscores the importance/need", r"\b(?:this|these findings|these results) (?:highlight|highlights|underscore|underscores|emphasize|emphasizes) the (?:importance|need|role|value|potential)\b"),
        ("has [ADJ] implications for", r"\b(?:has|have) (?:\w+ )?implications for\b"),
    ],
    "writing_conclusions": [
        ("in conclusion / to conclude", r"\b(?:in conclusion|to conclude|in summary|to summari[sz]e),"),
        ("in this paper/study, we have presented/shown", r"\bin this (?:paper|study|work),? we (?:have )?(?:presented|proposed|introduced|shown|demonstrated|developed|investigated|analyzed|studied)\b"),
        ("future work will/should/could", r"\bfuture (?:work|research|studies) (?:will|should|could|may|might|can)\b"),
        ("an interesting/promising direction for future work", r"\ban? (?:interesting|important|promising|natural|useful) (?:direction|avenue|area|topic) for future (?:work|research)\b"),
        ("paves the way / opens new avenues / sheds light", r"\b(?:pav(?:e|es|ing) the way|open(?:s|ing)? (?:up )?new (?:avenues|directions|possibilities)|shed(?:s|ding)? (?:new )?light on)\b"),
        ("we hope/believe that [our/this]", r"\bwe (?:hope|believe|expect|anticipate) that (?:our|this|these)\b"),
        ("further research/work is needed", r"\bfurther (?:research|work|studies|investigation|analysis) (?:is|are) (?:needed|required|necessary|warranted)\b"),
        ("provides [valuable] insights into", r"\bprovid(?:e|es|ed|ing) (?:\w+ )?insights? into\b"),
    ],
    "being_critical": [
        ("however, [existing/prior/these] [methods/studies]", r"\bhowever,?\s+(?:existing|prior|previous|current|traditional|most|these|such)\s+(?:methods|approaches|techniques|models|studies|works|systems|algorithms)\b"),
        ("suffers from / fails to", r"\b(?:suffer(?:s|ed|ing)? from|fail(?:s|ed|ing)? to)\b"),
        ("a major/main drawback/limitation/disadvantage", r"\ba (?:major|main|key|serious|primary|significant) (?:drawback|limitation|disadvantage|weakness|shortcoming|challenge)\b"),
        ("does/do not take [X] into account", r"\b(?:does|do|did) not (?:take [^.;]{1,35}? into account|account for|consider|capture|handle|support)\b"),
        ("is/are limited to / by", r"\b(?:is|are) (?:limited|restricted|confined) (?:to|by)\b"),
        ("relies/rely heavily on", r"\brel(?:y|ies|ied|ying) (?:heavily |solely |exclusively )?on\b"),
        ("in practice, however", r"\bin practice,?\s*(?:however|though)?\b"),
        ("cannot handle / scale to", r"\bcannot (?:handle|scale|capture|generalize|deal with|account for)\b"),
    ],
    "being_cautious": [
        ("may/might/could be [VBN/ADJ]", r"\b(?:may|might|could) be\b"),
        ("tends/tend to", r"\btend(?:s|ed)? to\b"),
        ("appears/seems to", r"\b(?:appear(?:s|ed)?|seem(?:s|ed)?) to\b"),
        ("is/are likely to", r"\b(?:is|are|was|were) (?:likely|unlikely) to\b"),
        ("suggests/indicates that", r"\b(?:suggest(?:s|ed)?|indicat(?:e|es|ed)) that\b"),
        ("at least in part / to some extent", r"\b(?:at least in part|to some extent|in part|to a certain extent)\b"),
        ("may/might not [always/necessarily]", r"\b(?:may|might|could) not (?:always |necessarily |fully )?\w+\b"),
        ("it is possible/likely/plausible that", r"\bit is (?:possible|likely|plausible|probable) that\b"),
    ],
    "comparing_and_contrasting": [
        ("in contrast to / by contrast", r"\b(?:in|by) contrast(?: to| with)?\b"),
        ("unlike [X],", r"\bunlike [^.;]{1,50}?,"),
        ("whereas / while [X], [Y]", r"\b(?:whereas|while)\b"),
        ("similar to [X]", r"\bsimilar to\b"),
        ("on the other hand", r"\bon the other hand\b"),
        ("rather than", r"\brather than\b"),
        ("not only ... but also", r"\bnot only\b[^.;]{0,160}?\bbut (?:also|rather)\b"),
        ("both X and Y", r"\bboth [^.;]{1,40}? and\b"),
    ],
    "defining_terms": [
        ("refers to / is referred to as", r"\b(?:refers? to|is referred to as|are referred to as)\b"),
        ("is/are known as / called", r"\b(?:is|are) (?:known as|called|termed)\b"),
        ("can be defined as / is defined as", r"\b(?:can be |is |are )defined as\b"),
        ("we define [X] as", r"\bwe define [^.;]{1,40}? as\b"),
        ("i.e.,", r"\bi\.e\."),
        ("e.g.,", r"\be\.g\."),
    ],
    "explaining_causality": [
        ("because of / due to", r"\b(?:because of|due to|owing to)\b"),
        ("as a result / consequently / therefore / thus", r"\b(?:as a result|consequently|therefore|thus|hence)\b"),
        ("leads/lead to / results/result in", r"\b(?:lead(?:s|ing)? to|led to|result(?:s|ed|ing)? in)\b"),
        ("is/are caused by / driven by / attributed to", r"\b(?:is|are|was|were) (?:caused|driven|induced|triggered|motivated|attributed) (?:by|to)\b"),
        ("gives/give rise to", r"\b(?:give|gives|gave|giving) rise to\b"),
        ("plays a role in / contributes to", r"\bcontribut(?:e|es|ed|ing) to\b"),
        ("thereby [VBG]", r"\bthereby \w+ing\b"),
    ],
    "signalling_transition": [
        ("however,", r"(?:^|[.!?]\s+)however,"),
        ("furthermore, / moreover,", r"(?:^|[.!?]\s+)(?:furthermore|moreover),"),
        ("additionally, / in addition,", r"(?:^|[.!?]\s+)(?:additionally|in addition),"),
        ("for example, / for instance,", r"\bfor (?:example|instance),?"),
        ("in particular, / specifically,", r"(?:^|[.!?]\s+)(?:in particular|specifically),"),
        ("nevertheless, / nonetheless,", r"(?:^|[.!?]\s+)(?:nevertheless|nonetheless),"),
        ("first, ... second,", r"\bfirst,[^.]{10,250}\bsecond,"),
        ("it is worth noting / important to note", r"\bit (?:is|should be) (?:worth noting|important to note|noted|worth mentioning)\b"),
    ],
}
COMPILED_PB = {
    sec: [(name, re.compile(rx, re.I)) for name, rx in pats]
    for sec, pats in PHRASEBANK_PATTERNS.items()
}

REPORTING_VERBS = [
    "show", "find", "suggest", "demonstrate", "indicate", "reveal", "observe", "propose",
    "present", "introduce", "achieve", "outperform", "highlight", "underscore", "confirm",
    "establish", "report", "argue", "claim", "obtain", "identify", "provide", "enable",
    "improve", "reduce", "increase", "develop", "evaluate", "analyze", "investigate",
]
REPORTING_RES = {v: re.compile(r"\b" + v + r"(?:s|ed|ing|es)?\b", re.I) for v in REPORTING_VERBS}
# Fix irregular stems
REPORTING_RES["find"] = re.compile(r"\b(?:find|finds|found|finding)\b", re.I)
REPORTING_RES["show"] = re.compile(r"\b(?:show|shows|showed|shown|showing)\b", re.I)
REPORTING_RES["propose"] = re.compile(r"\bpropos(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["indicate"] = re.compile(r"\bindicat(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["demonstrate"] = re.compile(r"\bdemonstrat(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["observe"] = re.compile(r"\bobserv(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["introduce"] = re.compile(r"\bintroduc(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["achieve"] = re.compile(r"\bachiev(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["underscore"] = re.compile(r"\bunderscor(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["argue"] = re.compile(r"\bargu(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["provide"] = re.compile(r"\bprovid(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["enable"] = re.compile(r"\benabl(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["improve"] = re.compile(r"\bimprov(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["reduce"] = re.compile(r"\breduc(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["increase"] = re.compile(r"\bincreas(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["evaluate"] = re.compile(r"\bevaluat(?:e|es|ed|ing)\b", re.I)
REPORTING_RES["analyze"] = re.compile(r"\banaly[sz](?:e|es|ed|ing)\b", re.I)
REPORTING_RES["investigate"] = re.compile(r"\binvestigat(?:e|es|ed|ing)\b", re.I)

NOMINAL_SUFFIX_RE = re.compile(r"\b[a-z]{4,}(?:tion|sion|ment|ity|ness|ance|ence|ization|isation)s?\b", re.I)
ABSTRACT_NOUN_RE = re.compile(r"\b[a-z]{4,}(?:tion|sion|ment|ity|ness|ance|ence|ship|hood|ism|ology)s?\b", re.I)
NARRATIVE_CITE_RE = re.compile(
    r"\b[A-Z][a-zA-Z'-]+(?:\s+et\s+al\.?|\s+and\s+[A-Z][a-zA-Z'-]+)?\s*(?:\((?:19|20)\d\d[a-z]?\)|\[\d+(?:\s*[-,\u2013]\s*\d+)*\])"
)
PAREN_CITE_RE = re.compile(
    r"\([^()]*?(?:19|20)\d\d[a-z]?[^()]*\)|(?<!\w)\[\d+(?:\s*[-,\u2013,]\s*\d+)*\]"
)

# Rhetorical move classifier (based on references/moves.md)
MOVE_RULES = [
    ("future_work", re.compile(r"\b(?:future (?:work|research|studies|directions?)|further (?:research|work|studies|investigation)|promising (?:direction|avenue)|remain(?:s)? for future)\b", re.I)),
    ("limitation", re.compile(r"\b(?:limitation|limitations|drawback|caveat|threat(?:s)? to validity|cannot (?:rule out|generalize)|may not (?:fully )?(?:generalize|represent)|restricted to|limited to)\b", re.I)),
    ("roadmap", re.compile(r"\b(?:the (?:rest|remainder) of (?:this|the) paper|in section \d|section \d (?:presents|describes|discusses)|organized as follows)\b", re.I)),
    ("implication", re.compile(r"\b(?:implications?|paves? the way|sheds? (?:new )?light|opens? (?:up )?new|suggest(?:s|ing)? that|important for|useful for|enables? (?:new|better|practical)|broad(?:er)? impact|code is available|we release)\b", re.I)),
    ("gap", re.compile(r"\b(?:however,|yet |nevertheless,|unfortunately,|existing (?:methods|approaches|techniques|models|works|systems)|prior (?:work|methods|approaches)|remains? (?:largely |still )?(?:challenging|unclear|unexplored|unknown|open|difficult)|little is known|suffer(?:s)? from|fail(?:s)? to|lack(?:s|ing)?|bottleneck|drawback|shortcoming|challenge is|hard to|difficult to)\b", re.I)),
    ("aim", re.compile(r"\b(?:in this (?:paper|work|study|article),? we|we (?:propose|present|introduce|develop|design|formulate|study|investigate|examine|address|tackle|explore)|our (?:goal|aim|objective|contribution|contributions)|the (?:goal|aim|purpose) of this)\b", re.I)),
    ("result", re.compile(r"(?:\b(?:outperform|achieve|achieves|achieved|yield|yields|improve|improves|improved|reduce|reduces|reduced|increase|increases|increased|reach|reaches|reached|obtain|obtains|obtained|found that|show(?:s|ed)? that|demonstrate(?:s|d)? that|results? (?:show|indicate|demonstrate|reveal|confirm))\b|\b\d+(?:\.\d+)?\s*%|\bp\s*[<=>]\s*0?\.\d)", re.I)),
    ("comparison", re.compile(r"\b(?:compared (?:to|with)|in contrast|by contrast|unlike |whereas |outperform|baseline|state-of-the-art|prior (?:methods|approaches|state)|previous (?:methods|work|studies))\b", re.I)),
    ("method", re.compile(r"\b(?:we (?:use|used|train|trained|evaluate|evaluated|test|tested|collect|collected|measure|measured|apply|applied|compute|computed|build|built|implement|implemented|conduct|conducted)|was (?:performed|conducted|measured|evaluated|computed|trained)|were (?:collected|analyzed|evaluated|measured|trained)|algorithm|architecture|dataset|benchmark|experiment|protocol|pipeline)\b", re.I)),
]


def classify_move(sent, pos_ratio, section="abstract"):
    """Rule-based rhetorical move tagger aligned with references/moves.md."""
    # Check specific cues in priority order respecting position
    if MOVE_RULES[0][1].search(sent):
        return "future_work"
    if MOVE_RULES[2][1].search(sent):
        return "roadmap"
    if MOVE_RULES[1][1].search(sent) and pos_ratio >= 0.4:
        return "limitation"
    if pos_ratio < 0.35 and MOVE_RULES[4][1].search(sent):
        # Gap often appears in sentences 2-3
        if re.search(r"\b(?:however|yet|existing|prior|previous|challenge|limitation|difficult|fail|suffer|lack|unclear|unexplored|unknown|bottleneck|limited)\b", sent, re.I):
            return "gap"
    if MOVE_RULES[5][1].search(sent) and pos_ratio <= 0.75:
        return "aim"
    if MOVE_RULES[4][1].search(sent) and pos_ratio < 0.65:
        return "gap"
    if MOVE_RULES[6][1].search(sent) and pos_ratio >= 0.35:
        if MOVE_RULES[7][1].search(sent) and not re.search(r"\d+(?:\.\d+)?\s*%", sent):
            return "comparison"
        return "result"
    if MOVE_RULES[7][1].search(sent):
        return "comparison"
    if MOVE_RULES[8][1].search(sent):
        return "method"
    if MOVE_RULES[3][1].search(sent) and pos_ratio >= 0.65:
        return "implication"
    if pos_ratio < 0.35:
        return "background"
    if pos_ratio >= 0.8:
        return "implication"
    return "method" if section in ("abstract", "method") else "background"


def classify_ending(sent):
    if not sent:
        return "other"
    if re.search(r"\b(?:future (?:work|research|studies)|further (?:research|work|studies)|next step|open (?:question|direction))\b", sent, re.I):
        return "future_work"
    if re.search(r"\b(?:limitation|caveat|may not (?:generalize|represent)|caution|restricted to|limited to)\b", sent, re.I):
        return "limitation"
    if re.search(r"\b(?:implications?|paves? the way|sheds? (?:new )?light|opens? (?:up )?new|underscor|highlight(?:s|ing)? the (?:importance|need)|valuable insights?|broader|promising|potential for|useful for|meaningful)\b", sent, re.I):
        return "significance"
    if re.search(r"(?:\d+(?:\.\d+)?\s*%|\bp\s*[<=>]|\b(?:outperform|achieve|reduce|improve|increase|show|find|found|demonstrate|result|accuracy|error|speedup|faster|higher|lower)\b)", sent, re.I):
        return "result"
    if re.search(r"\b(?:available at|open-?source|code|github|release|dataset)\b", sent, re.I):
        return "artifact"
    return "other"


def mattr(tokens, window=100):
    """Moving-Average Type-Token Ratio over fixed-size windows (length-invariant lexical diversity)."""
    n = len(tokens)
    if n == 0:
        return 0.0
    if n <= window:
        return len(set(tokens)) / n
    counts = Counter(tokens[:window])
    distinct = len(counts)
    total = distinct / window
    steps = 1
    for i in range(window, n):
        out_w = tokens[i - window]
        in_w = tokens[i]
        counts[out_w] -= 1
        if counts[out_w] == 0:
            del counts[out_w]
            distinct -= 1
        if counts[in_w] == 0:
            distinct += 1
        counts[in_w] += 1
        total += distinct / window
        steps += 1
    return total / steps


def log_odds_dirichlet(c1, c2, bg=None, min_count=5, prior_mass=500.0):
    """Monroe, Colaresi, & Quinn (2008) log-odds ratio with informative Dirichlet prior.
    Scales background prior mass to `prior_mass` so large corpus size ratios do not invert signs."""
    vocab = {w for w in set(c1) | set(c2) if c1[w] + c2[w] >= min_count}
    if not vocab:
        return []
    n1 = sum(c1.values()) or 1
    n2 = sum(c2.values()) or 1
    if bg is None:
        # Equal-weight mixture of the two relative frequency distributions as prior
        alpha = {}
        for w in vocab:
            p = 0.5 * (c1[w] / n1) + 0.5 * (c2[w] / n2)
            alpha[w] = max(p * prior_mass, 0.05)
    else:
        bg_tot = sum(bg.get(w, 0) for w in vocab) or 1
        alpha = {w: max((bg.get(w, 0) / bg_tot) * prior_mass, 0.05) for w in vocab}
    alpha0 = sum(alpha.values())
    results = []
    for w in vocab:
        a = alpha[w]
        y1, y2 = c1[w], c2[w]
        num1 = y1 + a
        den1 = n1 + alpha0 - num1
        num2 = y2 + a
        den2 = n2 + alpha0 - num2
        if den1 <= 0 or den2 <= 0:
            continue
        delta = math.log(num1 / den1) - math.log(num2 / den2)
        var = (1.0 / num1) + (1.0 / num2)
        z = delta / math.sqrt(var)
        r1 = y1 / n1 * 10000
        r2 = y2 / n2 * 10000
        results.append((z, w, y1, y2, round(r1, 2), round(r2, 2)))
    results.sort(reverse=True)
    return results


def fast_doc_metrics(text, allow_para_stats=True, s_cut=16, l_cut=27, want_ngrams=False):
    """Fast standard-library metrics computed on every document."""
    paras = [p["text"] for p in scan.split_paragraphs(text) if not p["heading"]]
    if not paras:
        return None
    all_sents = []
    para_sent_lens = []
    para_word_counts = []
    for p in paras:
        ss = [s for s in scan.split_sentences(p) if len(scan.words(s)) >= 3]
        if not ss:
            continue
        lens = [len(scan.words(s)) for s in ss]
        all_sents.extend(ss)
        para_sent_lens.append(lens)
        para_word_counts.append(sum(lens))
    if not all_sents:
        return None

    sent_lens = [len(scan.words(s)) for s in all_sents]
    body = " ".join(all_sents)
    toks = [w.lower() for w in re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*", body)]
    n_words = len(toks)
    if n_words < 20:
        return None

    # Rhythm S/M/L (only on genuine paragraphs)
    run2 = Counter()
    run3 = Counter()
    flat3 = 0
    win3 = 0
    first_lens = []
    last_lens = []
    para_with_flat = 0
    eligible_paras = 0
    if allow_para_stats:
        for lens in para_sent_lens:
            if len(lens) >= 2:
                first_lens.append(lens[0])
                last_lens.append(lens[-1])
            classes = ["S" if x <= s_cut else ("L" if x >= l_cut else "M") for x in lens]
            for i in range(len(classes) - 1):
                run2[classes[i] + "+" + classes[i + 1]] += 1
            if len(lens) >= 3:
                eligible_paras += 1
                has_flat = False
                for i in range(len(lens) - 2):
                    run3[classes[i] + "+" + classes[i + 1] + "+" + classes[i + 2]] += 1
                    win3 += 1
                    tri = lens[i:i + 3]
                    if max(tri) - min(tri) <= 5:
                        flat3 += 1
                        has_flat = True
                if has_flat:
                    para_with_flat += 1

    # Openings
    first1 = Counter()
    first2 = Counter()
    n_add_open = 0
    n_rel_open = 0
    for s in all_sents:
        w = re.findall(r"[A-Za-z']+", s.lower())
        if w:
            first1[w[0]] += 1
        if len(w) >= 2:
            first2[w[0] + " " + w[1]] += 1
        ot, _ = scan.opener_type(s)
        if ot == "additive":
            n_add_open += 1
        elif ot == "relation":
            n_rel_open += 1

    # Per-1k counts
    per_k = lambda c: c / n_words * 1000.0
    we_n = sum(1 for w in toks if w in ("we", "our", "us", "ours", "ourselves"))
    i_n = sum(1 for w in toks if w in ("i", "my", "me", "mine", "myself"))
    art_n = sum(1 for w in toks if w in ("a", "an", "the"))
    hedges_n = len(re.findall(scan.HEDGES, body, re.I))
    boosters_n = len(re.findall(scan.BOOSTERS, body, re.I))
    eval_adj_n = len(scan.EVAL_ADJ_RE.findall(body))
    intens_n = len(scan.INTENSIFIER_RE.findall(body))
    passive_n = len(re.findall(r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?\w+(?:ed|en)\b", body, re.I))
    nom_n = len(NOMINAL_SUFFIX_RE.findall(body))
    zombie_n = len(scan.ZOMBIE_RE.findall(body))
    tail_n = len(scan.TAIL_RE.findall(body))
    nums_n = sum(scan.number_tokens(body).values())
    eg_n = len(re.findall(r"\be\.g\.", body, re.I))
    ie_n = len(re.findall(r"\bi\.e\.", body, re.I))
    nar_cite = len(NARRATIVE_CITE_RE.findall(body))
    par_cite = max(0, len(PAREN_CITE_RE.findall(body)) - nar_cite)
    dashes_n = body.count("\u2014") + len(re.findall(r"\s\u2013\s|\s--\s", body))

    # Scanner tell index
    sc = scan.scan_text(text, "txt", raw=text)

    # Reporting verbs
    rep_counts = {v: len(rx.findall(body)) for v, rx in REPORTING_RES.items()}

    # Phrasebank hits (boolean per paper)
    pb_hits = {}
    for sec, pats in COMPILED_PB.items():
        for name, rx in pats:
            if rx.search(body):
                pb_hits[(sec, name)] = 1

    # N-grams (2 to 5) & unigrams (only when requested to save CPU & RAM)
    uni = Counter(toks) if want_ngrams else None
    ng = Counter() if want_ngrams else None
    if want_ngrams:
        for n in (2, 3, 4, 5):
            for i in range(len(toks) - n + 1):
                ng[" ".join(toks[i:i + n])] += 1

    mean_sl = statistics.mean(sent_lens)
    sd_sl = statistics.pstdev(sent_lens) if len(sent_lens) > 1 else 0.0

    return {
        "n_words": n_words,
        "n_sents": len(sent_lens),
        "n_paras": len(para_word_counts) if allow_para_stats else 0,
        "sent_lens": sent_lens,
        "mean_sl": mean_sl,
        "sd_sl": sd_sl,
        "cv_sl": sd_sl / mean_sl if mean_sl else 0.0,
        "min_sl": min(sent_lens),
        "max_sl": max(sent_lens),
        "mean_para_words": statistics.mean(para_word_counts) if (allow_para_stats and para_word_counts) else None,
        "run2": run2,
        "run3": run3,
        "flat3": flat3,
        "win3": win3,
        "flat3_rate": (flat3 / win3 * 100.0) if win3 else None,
        "para_with_flat": para_with_flat,
        "eligible_paras": eligible_paras,
        "first_lens": first_lens,
        "last_lens": last_lens,
        "first1": first1,
        "first2": first2,
        "add_open_rate": n_add_open / len(sent_lens) * 100.0,
        "rel_open_rate": n_rel_open / len(sent_lens) * 100.0,
        "conn_per_1k": per_k(n_add_open + n_rel_open),
        "we_per_1k": per_k(we_n),
        "i_per_1k": per_k(i_n),
        "art_per_1k": per_k(art_n),
        "hedges_per_1k": per_k(hedges_n),
        "boosters_per_1k": per_k(boosters_n),
        "eval_adj_per_100w": eval_adj_n / n_words * 100.0,
        "intens_per_100w": intens_n / n_words * 100.0,
        "passive_per_1k": per_k(passive_n),
        "nom_per_1k": per_k(nom_n),
        "zombie_per_1k": per_k(zombie_n),
        "tail_per_1k": per_k(tail_n),
        "semi_per_1k": per_k(body.count(";")),
        "colon_per_1k": per_k(body.count(":")),
        "paren_per_1k": per_k(body.count("(")),
        "dash_per_1k": per_k(dashes_n),
        "eg_per_1k": per_k(eg_n),
        "ie_per_1k": per_k(ie_n),
        "nums_per_100w": nums_n / n_words * 100.0,
        "nar_cite_per_1k": per_k(nar_cite),
        "par_cite_per_1k": per_k(par_cite),
        "mattr100": mattr(toks, 100),
        "tell_index": sc["tell_index"],
        "ending": classify_ending(all_sents[-1]),
        "rep_counts": rep_counts,
        "pb_hits": pb_hits,
        "uni": uni,
        "ng": ng,
    }


def summarize_scalar_list(vals):
    clean = [v for v in vals if v is not None]
    if not clean:
        return None
    clean.sort()
    n = len(clean)
    return {
        "n": n,
        "mean": round(statistics.mean(clean), 3),
        "median": round(statistics.median(clean), 3),
        "p25": round(clean[int(0.25 * (n - 1))], 3),
        "p75": round(clean[int(0.75 * (n - 1))], 3),
        "sd": round(statistics.pstdev(clean), 3) if n > 1 else 0.0,
    }


def cohens_d(a, b):
    a = [x for x in a if x is not None]
    b = [x for x in b if x is not None]
    if len(a) < 2 or len(b) < 2:
        return 0.0
    ma, mb = statistics.mean(a), statistics.mean(b)
    va = statistics.pvariance(a)
    vb = statistics.pvariance(b)
    pooled = math.sqrt((va + vb) / 2.0)
    return round((mb - ma) / pooled, 3) if pooled > 1e-9 else 0.0


def aggregate_metrics(docs, keep_ngrams=False):
    if not docs:
        return {}
    scalar_keys = [
        "n_words", "n_sents", "mean_sl", "sd_sl", "cv_sl", "min_sl", "max_sl",
        "mean_para_words", "flat3_rate", "add_open_rate", "rel_open_rate", "conn_per_1k",
        "we_per_1k", "i_per_1k", "art_per_1k", "hedges_per_1k", "boosters_per_1k",
        "eval_adj_per_100w", "intens_per_100w", "passive_per_1k", "nom_per_1k", "zombie_per_1k",
        "tail_per_1k", "semi_per_1k", "colon_per_1k", "paren_per_1k", "dash_per_1k",
        "eg_per_1k", "ie_per_1k", "nums_per_100w", "nar_cite_per_1k", "par_cite_per_1k",
        "mattr100", "tell_index",
    ]
    out = {"docs": len(docs), "scalars": {}}
    for k in scalar_keys:
        out["scalars"][k] = summarize_scalar_list([d[k] for d in docs])

    # Pooled rhythm
    r2 = Counter()
    r3 = Counter()
    f1 = Counter()
    f2 = Counter()
    endings = Counter()
    rep = Counter()
    pb = Counter()
    tot_words = 0
    tot_flat3 = 0
    tot_win3 = 0
    tot_pflat = 0
    tot_epara = 0
    first_lens = []
    last_lens = []
    for d in docs:
        r2.update(d["run2"])
        r3.update(d["run3"])
        f1.update(d["first1"])
        f2.update(d["first2"])
        endings[d["ending"]] += 1
        for v, c in d["rep_counts"].items():
            rep[v] += c
        for pk in d["pb_hits"]:
            pb[pk] += 1
        tot_words += d["n_words"]
        tot_flat3 += d["flat3"]
        tot_win3 += d["win3"]
        tot_pflat += d["para_with_flat"]
        tot_epara += d["eligible_paras"]
        first_lens.extend(d["first_lens"])
        last_lens.extend(d["last_lens"])

    n2 = sum(r2.values()) or 1
    n3 = sum(r3.values()) or 1
    out["rhythm"] = {
        "total_2runs": sum(r2.values()),
        "total_3runs": sum(r3.values()),
        "run2_per_100": {k: round(v / n2 * 100.0, 2) for k, v in r2.most_common()},
        "run3_per_100": {k: round(v / n3 * 100.0, 2) for k, v in r3.most_common()},
        "flat3_per_100_windows": round(tot_flat3 / tot_win3 * 100.0, 2) if tot_win3 else None,
        "pct_paras_with_flat": round(tot_pflat / tot_epara * 100.0, 2) if tot_epara else None,
        "first_sent_len": summarize_scalar_list(first_lens),
        "last_sent_len": summarize_scalar_list(last_lens),
    }
    nsents_tot = sum(f1.values()) or 1
    out["openers"] = {
        "top_first1": [(w, c, round(c / nsents_tot * 100.0, 2)) for w, c in f1.most_common(25)],
        "top_first2": [(w, c, round(c / nsents_tot * 100.0, 2)) for w, c in f2.most_common(25)],
    }
    out["endings_pct"] = {k: round(v / len(docs) * 100.0, 2) for k, v in endings.most_common()}
    out["reporting_verbs_per_1k"] = {v: round(c / (tot_words or 1) * 1000.0, 3) for v, c in rep.most_common()}
    out["phrasebank_doc_counts"] = {
        f"{sec}::{name}": {"docs": cnt, "pct": round(cnt / len(docs) * 100.0, 2)}
        for (sec, name), cnt in pb.most_common()
    }
    if keep_ngrams:
        uni = Counter()
        ng = Counter()
        for d in docs:
            if d.get("uni"):
                uni.update(d["uni"])
            if d.get("ng"):
                ng.update(d["ng"])
        out["_uni"] = uni
        out["_ng"] = ng
    return out


def _worker_fast(task):
    """Process one file for parallel Pass 2 / Pass 4."""
    key, path, allow_para, s_cut, l_cut, want_ng = task
    if not os.path.exists(path):
        return None
    txt = open(path, encoding="utf-8").read().strip()
    m = fast_doc_metrics(txt, allow_para_stats=allow_para, s_cut=s_cut, l_cut=l_cut, want_ngrams=want_ng)
    if not m:
        return None
    # Drop raw sent_lens list after summary to keep IPC tiny
    m.pop("sent_lens", None)
    return key, m


# ---------------------------------------------------------------------------
# spaCy deep syntactic, clause, NP, verb-pair, and skeleton analysis
# ---------------------------------------------------------------------------
SUBORD_WORDS = {
    "that", "which", "who", "whom", "whose", "where", "when", "while", "whereas",
    "although", "though", "even", "because", "since", "if", "unless", "until",
    "before", "after", "whether", "as", "once", "so",
}


def analyze_spacy_docs(nlp, text_items):
    """Run batched spaCy parsing on list of (label, section, text). Returns aggregated syntactic profile."""
    stats = defaultdict(lambda: {
        "docs": 0, "sents": 0, "words": 0,
        "clauses_total": 0, "sent_types": Counter(),
        "sub_types": Counter(), "subordinators": Counter(), "sub_positions": Counter(),
        "trailing_ing": 0, "nonrest_which": 0, "rest_relcl": 0,
        "pos_open3": Counter(), "skeletons": Counter(), "coarse_skeletons": Counter(),
        "stacked_adj": 0, "np_lens": [], "abstract_nouns": 0, "total_nouns": 0,
        "verb_prep": Counter(), "verb_obj": Counter(),
        "spacy_passive": 0, "tense": Counter(),
    })

    # Stream through nlp.pipe for speed
    texts = [t[2] for t in text_items]
    for (label, section, _), doc in zip(text_items, nlp.pipe(texts, batch_size=64, n_process=4)):
        st = stats[label]
        st["docs"] += 1
        for sent in doc.sents:
            toks = [t for t in sent if not t.is_space]
            if len(toks) < 4:
                continue
            st["sents"] += 1
            word_toks = [t for t in toks if not t.is_punct]
            st["words"] += len(word_toks)

            # Opening POS trigram (first 3 non-space tokens, keeping punct to catch "ADV+PUNCT+...")
            if len(toks) >= 3:
                pos3 = "+".join(t.pos_ for t in toks[:3])
                st["pos_open3"][pos3] += 1

            # Root and clauses
            root = sent.root
            # Tense of root
            if root.tag_ in ("VBP", "VBZ"):
                # Check present perfect ("have/has + VBN")
                has_perf = any(c.dep_ == "aux" and c.lemma_.lower() == "have" for c in root.children)
                st["tense"]["pres_perf" if has_perf else "present"] += 1
            elif root.tag_ == "VBD":
                st["tense"]["past"] += 1
            elif root.tag_ == "VBN":
                aux_tags = [c.tag_ for c in root.children if c.dep_ in ("aux", "auxpass")]
                if any(c.lemma_.lower() == "have" and c.tag_ in ("VBP", "VBZ") for c in root.children if c.dep_ == "aux"):
                    st["tense"]["pres_perf"] += 1
                elif any(t in ("VBD",) for t in aux_tags):
                    st["tense"]["past"] += 1
                elif any(t in ("VBP", "VBZ") for t in aux_tags):
                    st["tense"]["present"] += 1
                else:
                    st["tense"]["other"] += 1
            else:
                st["tense"]["other"] += 1

            # Passive check via dependency
            if any(t.dep_ in ("nsubjpass", "auxpass") for t in toks):
                st["spacy_passive"] += 1

            # Clauses & subordination
            n_coord_clauses = 0
            n_sub_clauses = 0
            sub_tags_in_sent = []
            s_start = toks[0].i
            s_end = toks[-1].i
            root_i = root.i

            for t in toks:
                if t.dep_ == "conj" and t.pos_ in ("VERB", "AUX") and t.head == root:
                    n_coord_clauses += 1
                elif t.dep_ in ("advcl", "relcl", "ccomp", "xcomp", "acl", "csubj"):
                    n_sub_clauses += 1
                    # Classify subordinate type
                    is_to = any(c.dep_ == "aux" and c.lower_ == "to" for c in t.children)
                    is_part = t.tag_ in ("VBG", "VBN") and not any(c.dep_ in ("aux", "auxpass") for c in t.children)
                    if t.dep_ == "relcl":
                        stype = "relative"
                        # Check ", which" non-restrictive
                        sub_span = list(t.subtree)
                        first_sub = sub_span[0]
                        prev_i = first_sub.i - 1
                        prev_comma = prev_i >= sent.start and doc[prev_i].text == ","
                        has_which = any(c.lower_ == "which" for c in sub_span[:3])
                        if prev_comma and has_which:
                            st["nonrest_which"] += 1
                        else:
                            st["rest_relcl"] += 1
                    elif is_part:
                        stype = "participial"
                        # Trailing ", VBG..." near end of sentence
                        if t.tag_ == "VBG" and t.i > root_i:
                            sub_span = list(t.subtree)
                            prev_i = sub_span[0].i - 1
                            if prev_i >= sent.start and doc[prev_i].text == ",":
                                st["trailing_ing"] += 1
                    elif is_to or t.dep_ == "xcomp":
                        stype = "infinitival"
                    elif t.dep_ == "advcl":
                        stype = "adverbial"
                    else:
                        stype = "complement"
                    st["sub_types"][stype] += 1

                    # Position relative to root
                    sub_span = list(t.subtree)
                    sub_start = sub_span[0].i
                    sub_end = sub_span[-1].i
                    if sub_start <= s_start + 2 and sub_end < root_i:
                        pos_cat = "fronted"
                    elif sub_start > root_i:
                        pos_cat = "final"
                    else:
                        pos_cat = "embedded"
                    st["sub_positions"][pos_cat] += 1
                    sub_tags_in_sent.append(f"{pos_cat}:{stype}")

                    # Subordinator word
                    for c in t.children:
                        if c.dep_ == "mark" or (t.dep_ == "relcl" and c.lower_ in SUBORD_WORDS):
                            w = c.lower_
                            if w in SUBORD_WORDS:
                                st["subordinators"][w] += 1
                            break

            st["clauses_total"] += 1 + n_coord_clauses + n_sub_clauses
            if n_sub_clauses == 0 and n_coord_clauses == 0:
                st["sent_types"]["simple"] += 1
            elif n_sub_clauses == 0 and n_coord_clauses > 0:
                st["sent_types"]["compound"] += 1
            elif n_sub_clauses > 0 and n_coord_clauses == 0:
                st["sent_types"]["complex"] += 1
            else:
                st["sent_types"]["compound_complex"] += 1

            # Skeleton: top-level dependency roles around root in surface order
            roles = []
            for c in root.children:
                if c.dep_ in ("punct", "aux", "neg", "det"):
                    continue
                if c.dep_ in ("nsubj", "nsubjpass", "expl", "csubj"):
                    roles.append("SUBJ_PASS" if c.dep_ == "nsubjpass" else "SUBJ")
                elif c.dep_ in ("dobj", "attr", "oprd", "acomp"):
                    roles.append("OBJ")
                elif c.dep_ == "prep":
                    roles.append("PP_FRONT" if c.i < root_i else "PP")
                elif c.dep_ == "advmod":
                    if c.i <= s_start + 1:
                        roles.append("ADV_FRONT")
                elif c.dep_ == "advcl":
                    is_vbg = c.tag_ == "VBG"
                    tag = "ING_TAIL" if (is_vbg and c.i > root_i) else ("ADVCL_FRONT" if c.i < root_i else "ADVCL")
                    roles.append(tag)
                elif c.dep_ in ("ccomp", "xcomp"):
                    roles.append(c.dep_.upper())
                elif c.dep_ == "conj":
                    roles.append("CONJ")
            # Insert V at root position
            v_pos = sum(1 for c in root.children if c.i < root_i and c.dep_ in ("nsubj", "nsubjpass", "expl", "csubj", "prep", "advcl") or (c.dep_ == "advmod" and c.i <= s_start + 1))
            # Cleaner: build ordered list of (index, role)
            ord_roles = [(root_i, "V")]
            for c in root.children:
                if c.dep_ in ("nsubj", "nsubjpass", "expl", "csubj"):
                    ord_roles.append((c.i, "SUBJ_P" if c.dep_ == "nsubjpass" else "SUBJ"))
                elif c.dep_ in ("dobj", "attr", "acomp"):
                    ord_roles.append((c.i, "OBJ"))
                elif c.dep_ == "prep":
                    ord_roles.append((c.i, "PP"))
                elif c.dep_ == "advmod" and c.i <= s_start + 1:
                    ord_roles.append((c.i, "ADV"))
                elif c.dep_ == "advcl":
                    tag = "ING" if (c.tag_ == "VBG" and c.i > root_i) else "ADVCL"
                    ord_roles.append((c.i, tag))
                elif c.dep_ in ("ccomp", "xcomp"):
                    ord_roles.append((c.i, c.dep_.upper()))
                elif c.dep_ == "conj" and c.pos_ in ("VERB", "AUX"):
                    ord_roles.append((c.i, "CONJ_V"))
            ord_roles.sort()
            # Collapse adjacent duplicate PPs
            skel_parts = []
            for _, r in ord_roles:
                if skel_parts and skel_parts[-1] == r and r == "PP":
                    continue
                skel_parts.append(r)
            skel = "+".join(skel_parts[:7])
            st["skeletons"][skel] += 1

            # Stacked adjectives (2+ ADJ modifying same noun) & abstract nouns & verb pairs
            for t in toks:
                if t.pos_ == "NOUN":
                    st["total_nouns"] += 1
                    if ABSTRACT_NOUN_RE.match(t.text):
                        st["abstract_nouns"] += 1
                    adjs = [c for c in t.children if c.dep_ == "amod" and c.pos_ == "ADJ"]
                    if len(adjs) >= 2:
                        st["stacked_adj"] += 1
                elif t.pos_ == "VERB":
                    vlem = t.lemma_.lower()
                    if len(vlem) >= 2 and vlem.isalpha():
                        for c in t.children:
                            if c.dep_ == "prep" and c.lower_.isalpha():
                                st["verb_prep"][f"{vlem} {c.lower_}"] += 1
                            elif c.dep_ == "dobj" and c.pos_ == "NOUN" and c.lemma_.isalpha():
                                st["verb_obj"][f"{vlem} {c.lemma_.lower()}"] += 1

        # Noun-phrase lengths
        for nc in doc.noun_chunks:
            n_nc = sum(1 for t in nc if not t.is_punct and not t.is_space)
            if n_nc >= 1:
                st["np_lens"].append(n_nc)

    # Summarize per label
    out = {}
    for label, st in stats.items():
        ns = st["sents"] or 1
        nw = st["words"] or 1
        tn = st["total_nouns"] or 1
        out[label] = {
            "docs": st["docs"],
            "sents": st["sents"],
            "clauses_per_sent": round(st["clauses_total"] / ns, 3),
            "sent_types_pct": {k: round(v / ns * 100.0, 2) for k, v in st["sent_types"].items()},
            "sub_types_per_100s": {k: round(v / ns * 100.0, 2) for k, v in st["sub_types"].items()},
            "sub_positions_pct": {
                k: round(v / (sum(st["sub_positions"].values()) or 1) * 100.0, 2)
                for k, v in st["sub_positions"].items()
            },
            "top_subordinators_per_100s": [
                (w, round(c / ns * 100.0, 2)) for w, c in st["subordinators"].most_common(15)
            ],
            "trailing_ing_per_100s": round(st["trailing_ing"] / ns * 100.0, 2),
            "nonrest_which_per_100s": round(st["nonrest_which"] / ns * 100.0, 2),
            "rest_relcl_per_100s": round(st["rest_relcl"] / ns * 100.0, 2),
            "top_pos_open3_pct": [(k, round(v / ns * 100.0, 2)) for k, v in st["pos_open3"].most_common(15)],
            "top_skeletons_pct": [(k, round(v / ns * 100.0, 2)) for k, v in st["skeletons"].most_common(25)],
            "_skeleton_counts": dict(st["skeletons"]),
            "stacked_adj_per_1k": round(st["stacked_adj"] / nw * 1000.0, 2),
            "mean_np_len": round(statistics.mean(st["np_lens"]), 3) if st["np_lens"] else 0,
            "pct_np_ge4": round(sum(1 for x in st["np_lens"] if x >= 4) / (len(st["np_lens"]) or 1) * 100.0, 2),
            "abstract_noun_pct": round(st["abstract_nouns"] / tn * 100.0, 2),
            "spacy_passive_per_100s": round(st["spacy_passive"] / ns * 100.0, 2),
            "tense_pct": {k: round(v / ns * 100.0, 2) for k, v in st["tense"].items()},
            "top_verb_prep": [(k, round(v / nw * 1000.0, 3)) for k, v in st["verb_prep"].most_common(20)],
            "top_verb_obj": [(k, round(v / nw * 1000.0, 3)) for k, v in st["verb_obj"].most_common(20)],
            "_vp_counts": dict(st["verb_prep"]),
            "_vo_counts": dict(st["verb_obj"]),
        }
    return out


def analyze_moves_pairs(selected_300):
    """Compare rhetorical moves on 100 human vs 100 matched AI abstracts and 100 human vs 100 AI intros."""
    res = {}
    for sec, ai_sec in [("abstract", "abstract"), ("introduction", "intro")]:
        h_moves = Counter()
        a_moves = Counter()
        h_seq = Counter()
        a_seq = Counter()
        h_open = Counter()
        a_open = Counter()
        h_close = Counter()
        a_close = Counter()
        h_gap_words = Counter()
        a_gap_words = Counter()
        n_pairs = 0

        for item in selected_300:
            if sec == "introduction" and not item["make_intro"]:
                continue
            rid = item["id"]
            hp = os.path.join(PAPERS_DIR, rid, f"{sec}.txt")
            ap = os.path.join(CONTRAST_DIR, "ai", item["generator"], f"{rid}-{ai_sec}-{item['style']}.md")
            if not (os.path.exists(hp) and os.path.exists(ap)):
                continue
            htxt = open(hp, encoding="utf-8").read().strip()
            if sec == "introduction":
                # First two paragraphs to match the AI prompt!
                hps = [p["text"] for p in scan.split_paragraphs(htxt) if not p["heading"]][:2]
                htxt = "\n\n".join(hps)
            atxt = open(ap, encoding="utf-8").read().strip()
            hsents = [s for p in scan.split_paragraphs(htxt) if not p["heading"] for s in scan.split_sentences(p["text"]) if len(scan.words(s)) >= 3]
            asents = [s for p in scan.split_paragraphs(atxt) if not p["heading"] for s in scan.split_sentences(p["text"]) if len(scan.words(s)) >= 3]
            if not hsents or not asents:
                continue
            n_pairs += 1
            if n_pairs > 100:
                break

            hm = [classify_move(s, i / max(len(hsents) - 1, 1), sec) for i, s in enumerate(hsents)]
            am = [classify_move(s, i / max(len(asents) - 1, 1), sec) for i, s in enumerate(asents)]
            h_moves.update(hm)
            a_moves.update(am)
            h_open[hm[0]] += 1
            a_open[am[0]] += 1
            h_close[hm[-1]] += 1
            a_close[am[-1]] += 1
            for i in range(len(hm) - 1):
                h_seq[f"{hm[i]}->{hm[i+1]}"] += 1
            for i in range(len(am) - 1):
                a_seq[f"{am[i]}->{am[i+1]}"] += 1
            for s, mv in zip(hsents, hm):
                if mv == "gap":
                    toks = re.findall(r"[a-z]+", s.lower())
                    for i in range(len(toks) - 1):
                        h_gap_words[toks[i] + " " + toks[i + 1]] += 1
            for s, mv in zip(asents, am):
                if mv == "gap":
                    toks = re.findall(r"[a-z]+", s.lower())
                    for i in range(len(toks) - 1):
                        a_gap_words[toks[i] + " " + toks[i + 1]] += 1

        ht = sum(h_moves.values()) or 1
        at = sum(a_moves.values()) or 1
        res[sec] = {
            "pairs": n_pairs,
            "human_moves_pct": {k: round(v / ht * 100.0, 2) for k, v in h_moves.most_common()},
            "ai_moves_pct": {k: round(v / at * 100.0, 2) for k, v in a_moves.most_common()},
            "human_open_pct": {k: round(v / max(n_pairs, 1) * 100.0, 1) for k, v in h_open.most_common()},
            "ai_open_pct": {k: round(v / max(n_pairs, 1) * 100.0, 1) for k, v in a_open.most_common()},
            "human_close_pct": {k: round(v / max(n_pairs, 1) * 100.0, 1) for k, v in h_close.most_common()},
            "ai_close_pct": {k: round(v / max(n_pairs, 1) * 100.0, 1) for k, v in a_close.most_common()},
            "human_top_transitions": h_seq.most_common(12),
            "ai_top_transitions": a_seq.most_common(12),
            "human_gap_bigrams": h_gap_words.most_common(15),
            "ai_gap_bigrams": a_gap_words.most_common(15),
        }
    return res


def main():
    import spacy
    rng = random.Random(20261212)

    print("[analyze] Loading manifest...")
    manifest = list(csv.DictReader(open(os.path.join(CORPUS_DIR, "manifest.csv"), encoding="utf-8")))
    print(f"  manifest rows: {len(manifest):,}")

    # Step 1: Compute empirical S/M/L tertile cut points from the 2010-2019 human corpus
    print("[analyze] Pass 1: computing human corpus S/M/L sentence-length cut points...")
    all_human_lens = []
    sec_human_lens = defaultdict(list)
    sample_for_cuts = manifest[:]
    for row in sample_for_cuts:
        rid = row["id"]
        secs = [s for s in row["sections"].split(";") if s and s != "arxiv_abstract"]
        for sec in secs:
            p = os.path.join(PAPERS_DIR, rid, f"{sec}.txt")
            if not os.path.exists(p):
                continue
            txt = open(p, encoding="utf-8").read()
            for para in scan.split_paragraphs(txt):
                if para["heading"]:
                    continue
                for s in scan.split_sentences(para["text"]):
                    wc = len(scan.words(s))
                    if 3 <= wc <= 120:
                        all_human_lens.append(wc)
                        sec_human_lens[sec].append(wc)
    all_human_lens.sort()
    n_hl = len(all_human_lens)
    s_cut = all_human_lens[int(n_hl / 3)]
    l_cut = all_human_lens[int(2 * n_hl / 3)]
    print(f"  Human sentence count: {n_hl:,} | S <= {s_cut} | M = {s_cut+1}..{l_cut-1} | L >= {l_cut}")
    sec_cuts = {}
    for sec, ls in sec_human_lens.items():
        ls.sort()
        sec_cuts[sec] = {
            "n_sents": len(ls),
            "s_cut": ls[int(len(ls) / 3)],
            "l_cut": ls[int(2 * len(ls) / 3)],
            "median": ls[len(ls) // 2],
            "mean": round(statistics.mean(ls), 2),
        }

    # Step 2: Fast full-corpus analysis across Human 2010-2019 (parallelized across 8 cores)
    print("[analyze] Pass 2: fast metrics on 2010-2019 human corpus (8 workers)...")
    human_abs_docs = []
    human_by_group = defaultdict(list)
    human_by_region = defaultdict(list)
    human_by_section = defaultdict(list)
    spacy_queue = []

    spacy_grp_counts = Counter()
    spacy_sec_counts = Counter()
    spacy_reg_counts = Counter()
    p2_tasks = []

    for row in manifest:
        rid = row["id"]
        grp = row["group"]
        reg = row["region"]
        is_acl_flat = "ft:ACL-OCL:" in row["license"]
        secs = [s for s in row["sections"].split(";") if s and s != "arxiv_abstract"]
        for sec in secs:
            p = os.path.join(PAPERS_DIR, rid, f"{sec}.txt")
            if not os.path.exists(p):
                continue
            allow_para = not (is_acl_flat and sec != "abstract")
            want_ng = (sec == "abstract" and grp != "grant")
            p2_tasks.append(((grp, reg, sec), p, allow_para, s_cut, l_cut, want_ng))
            if sec == "abstract":
                if spacy_grp_counts[grp] < 300:
                    txt = open(p, encoding="utf-8").read().strip()
                    spacy_queue.append(("human_abs", "abstract", txt))
                    spacy_queue.append((f"human_grp:{grp}", "abstract", txt))
                    if grp != "grant" and spacy_reg_counts[reg] < 600:
                        spacy_queue.append((f"human_reg:{reg}", "abstract", txt))
                        spacy_reg_counts[reg] += 1
                    spacy_grp_counts[grp] += 1
            else:
                if spacy_sec_counts[sec] < 250:
                    txt = open(p, encoding="utf-8").read().strip()
                    spacy_queue.append((f"human_sec:{sec}", sec, txt))
                    spacy_sec_counts[sec] += 1

    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_worker_fast, p2_tasks, chunksize=64):
            if not res:
                continue
            (grp, reg, sec), m = res
            human_by_section[sec].append(m)
            if sec == "abstract":
                if grp != "grant":
                    human_abs_docs.append(m)
                    human_by_region[reg].append(m)
                human_by_group[grp].append(m)

    print(f"  Human abstracts={len(human_abs_docs):,}, grant={len(human_by_group['grant']):,}, sections={ {k: len(v) for k, v in human_by_section.items()} }")

    # Step 3: Matched AI texts & exact human pairs
    print("[analyze] Pass 3: matched AI texts & within-pair diffs...")
    selected_300 = json.load(open(os.path.join(CONTRAST_DIR, "selected_300.json"), encoding="utf-8"))
    ai_all_abs = []
    ai_by_gen = defaultdict(list)
    ai_by_style = defaultdict(list)
    ai_by_sec = defaultdict(list)
    paired_abs_h = []
    paired_abs_a = []
    paired_intro_h = []
    paired_intro_a = []
    paired_rw_h = []
    paired_rw_a = []

    for item in selected_300:
        rid = item["id"]
        gen = item["generator"]
        style = item["style"]
        for h_sec, a_sec in [("abstract", "abstract"), ("introduction", "intro"), ("related_work", "related_work")]:
            ap = os.path.join(CONTRAST_DIR, "ai", gen, f"{rid}-{a_sec}-{style}.md")
            hp = os.path.join(PAPERS_DIR, rid, f"{h_sec}.txt")
            if not (os.path.exists(ap) and os.path.exists(hp)):
                continue
            atxt = open(ap, encoding="utf-8").read().strip()
            htxt = open(hp, encoding="utf-8").read().strip()
            if h_sec == "introduction":
                hps = [p["text"] for p in scan.split_paragraphs(htxt) if not p["heading"]][:2]
                htxt = "\n\n".join(hps)
            am = fast_doc_metrics(atxt, allow_para_stats=True, s_cut=s_cut, l_cut=l_cut, want_ngrams=(h_sec == "abstract"))
            hm = fast_doc_metrics(htxt, allow_para_stats=True, s_cut=s_cut, l_cut=l_cut, want_ngrams=False)
            if not (am and hm):
                continue
            ai_by_sec[h_sec].append(am)
            spacy_queue.append((f"ai_sec:{h_sec}", h_sec, atxt))
            if h_sec == "abstract":
                ai_all_abs.append(am)
                ai_by_gen[gen].append(am)
                ai_by_style[style].append(am)
                paired_abs_h.append(hm)
                paired_abs_a.append(am)
                spacy_queue.append(("ai_abs", "abstract", atxt))
                spacy_queue.append((f"ai_gen:{gen}", "abstract", atxt))
                spacy_queue.append((f"ai_style:{style}", "abstract", atxt))
                spacy_queue.append(("human_paired_abs", "abstract", htxt))
            elif h_sec == "introduction":
                paired_intro_h.append(hm)
                paired_intro_a.append(am)
                spacy_queue.append(("human_paired_intro", "introduction", htxt))
            elif h_sec == "related_work":
                paired_rw_h.append(hm)
                paired_rw_a.append(am)
                spacy_queue.append(("human_paired_rw", "related_work", htxt))

    print(f"  Matched pairs: abs={len(paired_abs_a)}, intro={len(paired_intro_a)}, rw={len(paired_rw_a)}")

    # Compute exact within-pair diffs (AI minus Human)
    def paired_diffs(h_list, a_list):
        keys = [
            "mean_sl", "sd_sl", "cv_sl", "flat3_rate", "add_open_rate", "rel_open_rate",
            "we_per_1k", "hedges_per_1k", "boosters_per_1k", "eval_adj_per_100w", "intens_per_100w",
            "passive_per_1k", "nom_per_1k", "zombie_per_1k", "tail_per_1k", "semi_per_1k",
            "colon_per_1k", "paren_per_1k", "dash_per_1k", "nums_per_100w", "mattr100", "tell_index",
        ]
        out = {"n_pairs": len(h_list)}
        for k in keys:
            diffs = [a[k] - h[k] for h, a in zip(h_list, a_list) if h[k] is not None and a[k] is not None]
            hvals = [h[k] for h in h_list if h[k] is not None]
            avals = [a[k] for a in a_list if a[k] is not None]
            if not diffs:
                continue
            out[k] = {
                "human_med": round(statistics.median(hvals), 3),
                "ai_med": round(statistics.median(avals), 3),
                "median_diff": round(statistics.median(diffs), 3),
                "mean_diff": round(statistics.mean(diffs), 3),
                "cohens_d": cohens_d(hvals, avals),
                "pct_ai_higher": round(sum(1 for x in diffs if x > 0) / len(diffs) * 100.0, 1),
            }
        return out

    # Step 4: 2025-2026 LLM-era population (NO country/region!) & disclosed subset (parallelized)
    print("[analyze] Pass 4: 2025-2026 LLM-era population & disclosed LLM-editing subset (8 workers)...")
    llm_abs_docs = []
    llm_by_group = defaultdict(list)
    llm_by_section = defaultdict(list)
    disc_abs_docs = []
    disc_sec_docs = []

    oa2526_path = os.path.join(LLM_DIR, "raw", "openalex_2025_2026.jsonl")
    ft2526_path = os.path.join(LLM_DIR, "raw", "fulltext_2025_2026.json")
    ft2526 = json.load(open(ft2526_path, encoding="utf-8")) if os.path.exists(ft2526_path) else {}

    p4_tasks = []
    spacy_llm_grp = Counter()
    if os.path.exists(oa2526_path):
        for line in open(oa2526_path, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            rid = r["id"]
            grp = r["group"]
            p = os.path.join(LLM_PAPERS_DIR, rid, "abstract.txt")
            if not os.path.exists(p):
                continue
            p4_tasks.append((("abs", grp, False), p, True, s_cut, l_cut, True))
            if spacy_llm_grp[grp] < 200:
                spacy_queue.append(("llm2526_abs", "abstract", open(p, encoding="utf-8").read().strip()))
                spacy_llm_grp[grp] += 1

    spacy_llm_sec = Counter()
    for rid, info in ft2526.items():
        is_disc = info.get("has_llm_disclosure", False)
        if is_disc:
            ap = os.path.join(LLM_PAPERS_DIR, rid, "abstract.txt")
            if os.path.exists(ap):
                p4_tasks.append((("disc_abs", "disclosed", True), ap, True, s_cut, l_cut, False))
                spacy_queue.append(("disclosed_abs", "abstract", open(ap, encoding="utf-8").read().strip()))
        for sec in info.get("sections", []):
            if sec == "abstract":
                continue
            p = os.path.join(LLM_PAPERS_DIR, rid, f"{sec}.txt")
            if not os.path.exists(p):
                continue
            p4_tasks.append((("sec", sec, is_disc), p, True, s_cut, l_cut, False))
            if spacy_llm_sec[sec] < 120:
                spacy_queue.append((f"llm2526_sec:{sec}", sec, open(p, encoding="utf-8").read().strip()))
                spacy_llm_sec[sec] += 1
            if is_disc and sec in ("introduction", "discussion"):
                spacy_queue.append(("disclosed_sec", sec, open(p, encoding="utf-8").read().strip()))

    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_worker_fast, p4_tasks, chunksize=64):
            if not res:
                continue
            (kind, val, is_disc), m = res
            if kind == "abs":
                llm_abs_docs.append(m)
                llm_by_group[val].append(m)
            elif kind == "disc_abs":
                disc_abs_docs.append(m)
            elif kind == "sec":
                llm_by_section[val].append(m)
                if is_disc:
                    disc_sec_docs.append(m)

    print(f"  2025-2026 abstracts={len(llm_abs_docs):,}, full_sections={sum(len(v) for v in llm_by_section.values()):,}, disclosed_abs={len(disc_abs_docs)}, disclosed_secs={len(disc_sec_docs)}")

    # Step 5: Eval AI drafts & eval/outputs rewrites (analysis only, never in skill or bank!)
    print("[analyze] Pass 5: eval drafts & eval/outputs rewrites...")
    eval_drafts = []
    for folder in [os.path.join(ROOT, "eval", "samples"), os.path.join(ROOT, "eval", "heldout", "samples")]:
        if not os.path.isdir(folder):
            continue
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".md"):
                continue
            txt = open(os.path.join(folder, fn), encoding="utf-8").read().strip()
            m = fast_doc_metrics(txt, allow_para_stats=True, s_cut=s_cut, l_cut=l_cut)
            if m:
                eval_drafts.append(m)
                spacy_queue.append(("eval_drafts", "mixed", txt))

    eval_outputs = {}
    out_root = os.path.join(ROOT, "eval", "outputs")
    for cond in [
        "blader-humanizer", "aiscientists-academic-humanizer", "matsui-humanizer-academic",
        "ours-polish", "ours-rebuild", "ours-rebuild-specifics", "claude-web-rebuild",
    ]:
        cdir = os.path.join(out_root, cond)
        if not os.path.isdir(cdir):
            continue
        cdocs = []
        for fn in sorted(os.listdir(cdir)):
            if not fn.endswith(".md"):
                continue
            txt = open(os.path.join(cdir, fn), encoding="utf-8").read().strip()
            m = fast_doc_metrics(txt, allow_para_stats=True, s_cut=s_cut, l_cut=l_cut)
            if m:
                cdocs.append(m)
                spacy_queue.append((f"eval_out:{cond}", "mixed", txt))
        eval_outputs[cond] = aggregate_metrics(cdocs, keep_ngrams=False)

    # Step 6: Aggregate fast metrics + log-odds n-grams & unigrams
    print("[analyze] Pass 6: aggregating & computing Monroe et al. (2008) log-odds...")
    agg_human_abs = aggregate_metrics(human_abs_docs, keep_ngrams=True)
    agg_ai_abs = aggregate_metrics(ai_all_abs, keep_ngrams=True)
    agg_llm_abs = aggregate_metrics(llm_abs_docs, keep_ngrams=True)
    agg_eval_drafts = aggregate_metrics(eval_drafts, keep_ngrams=True)

    # Log-odds: AI vs Human (unigrams and 2-5 grams)
    lo_uni_ai_vs_h = log_odds_dirichlet(agg_ai_abs["_uni"], agg_human_abs["_uni"], min_count=10)
    lo_ng_ai_vs_h = log_odds_dirichlet(agg_ai_abs["_ng"], agg_human_abs["_ng"], min_count=8)

    # Log-odds: 2025-2026 vs 2010-2019 (LLM-era drift!)
    lo_uni_2526_vs_h = log_odds_dirichlet(agg_llm_abs["_uni"], agg_human_abs["_uni"], min_count=30)
    lo_ng_2526_vs_h = log_odds_dirichlet(agg_llm_abs["_ng"], agg_human_abs["_ng"], min_count=20)

    # Strip large raw Counter objects before JSON serialization
    for a in (agg_human_abs, agg_ai_abs, agg_llm_abs, agg_eval_drafts):
        a.pop("_uni", None)
        a.pop("_ng", None)

    # Step 7: Moves comparison (100 human vs 100 matched AI abstracts & intros)
    print("[analyze] Pass 7: rhetorical moves comparison (100 abstracts + 100 intros)...")
    moves_cmp = analyze_moves_pairs(selected_300)

    # Step 8: Run spaCy deep syntactic/clause/skeleton analysis
    print(f"[analyze] Pass 8: running spaCy en_core_web_sm on {len(spacy_queue):,} texts...")
    nlp = spacy.load("en_core_web_sm", disable=["ner"])
    spacy_res = analyze_spacy_docs(nlp, spacy_queue)

    # Skeleton log-odds: AI vs Human abstracts
    skel_ai = Counter(spacy_res.get("ai_abs", {}).get("_skeleton_counts", {}))
    skel_h = Counter(spacy_res.get("human_abs", {}).get("_skeleton_counts", {}))
    lo_skel = log_odds_dirichlet(skel_ai, skel_h, min_count=10)

    # Verb-prep & verb-obj log-odds
    vp_ai = Counter(spacy_res.get("ai_abs", {}).get("_vp_counts", {}))
    vp_h = Counter(spacy_res.get("human_abs", {}).get("_vp_counts", {}))
    lo_vp = log_odds_dirichlet(vp_ai, vp_h, min_count=8)

    vo_ai = Counter(spacy_res.get("ai_abs", {}).get("_vo_counts", {}))
    vo_h = Counter(spacy_res.get("human_abs", {}).get("_vo_counts", {}))
    lo_vo = log_odds_dirichlet(vo_ai, vo_h, min_count=6)

    for v in spacy_res.values():
        v.pop("_skeleton_counts", None)
        v.pop("_vp_counts", None)
        v.pop("_vo_counts", None)

    # Assemble final JSON
    final = {
        "rhythm_cut_points": {"s_max": s_cut, "m_min": s_cut + 1, "m_max": l_cut - 1, "l_min": l_cut, "total_human_sents": n_hl, "by_section": sec_cuts},
        "human_abstracts": agg_human_abs,
        "human_by_group": {g: aggregate_metrics(ds) for g, ds in sorted(human_by_group.items())},
        "human_by_region": {r: aggregate_metrics(ds) for r, ds in sorted(human_by_region.items())},
        "human_by_section": {s: aggregate_metrics(ds) for s, ds in sorted(human_by_section.items())},
        "matched_ai_abstracts": agg_ai_abs,
        "matched_ai_by_generator": {g: aggregate_metrics(ds) for g, ds in sorted(ai_by_gen.items())},
        "matched_ai_by_style": {s: aggregate_metrics(ds) for s, ds in sorted(ai_by_style.items())},
        "matched_ai_by_section": {s: aggregate_metrics(ds) for s, ds in sorted(ai_by_sec.items())},
        "paired_diffs": {
            "abstract": paired_diffs(paired_abs_h, paired_abs_a),
            "introduction": paired_diffs(paired_intro_h, paired_intro_a),
            "related_work": paired_diffs(paired_rw_h, paired_rw_a),
        },
        "llm_2025_2026_abstracts": agg_llm_abs,
        "llm_2025_2026_by_group": {g: aggregate_metrics(ds) for g, ds in sorted(llm_by_group.items())},
        "llm_2025_2026_by_section": {s: aggregate_metrics(ds) for s, ds in sorted(llm_by_section.items())},
        "disclosed_llm_abstracts": aggregate_metrics(disc_abs_docs),
        "disclosed_llm_sections": aggregate_metrics(disc_sec_docs),
        "eval_drafts": agg_eval_drafts,
        "eval_outputs": eval_outputs,
        "log_odds": {
            "ai_favored_words": lo_uni_ai_vs_h[:40],
            "human_favored_words": lo_uni_ai_vs_h[-40:][::-1],
            "ai_favored_ngrams": [x for x in lo_ng_ai_vs_h if len(x[1].split()) >= 3][:40],
            "human_favored_ngrams": [x for x in lo_ng_ai_vs_h if len(x[1].split()) >= 3][-40:][::-1],
            "ai_favored_bigrams": [x for x in lo_ng_ai_vs_h if len(x[1].split()) == 2][:30],
            "human_favored_bigrams": [x for x in lo_ng_ai_vs_h if len(x[1].split()) == 2][-30:][::-1],
            "era_2526_rising_words": lo_uni_2526_vs_h[:40],
            "era_2526_falling_words": lo_uni_2526_vs_h[-40:][::-1],
            "era_2526_rising_ngrams": [x for x in lo_ng_2526_vs_h if len(x[1].split()) >= 3][:35],
            "era_2526_falling_ngrams": [x for x in lo_ng_2526_vs_h if len(x[1].split()) >= 3][-35:][::-1],
            "ai_favored_skeletons": lo_skel[:20],
            "human_favored_skeletons": lo_skel[-20:][::-1],
            "ai_favored_verb_prep": lo_vp[:20],
            "human_favored_verb_prep": lo_vp[-20:][::-1],
            "ai_favored_verb_obj": lo_vo[:20],
            "human_favored_verb_obj": lo_vo[-20:][::-1],
        },
        "moves": moves_cmp,
        "spacy": spacy_res,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(final, fh, indent=1, ensure_ascii=False)
    print(f"[analyze] DONE! Saved full results to {OUT_JSON} ({os.path.getsize(OUT_JSON)/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
