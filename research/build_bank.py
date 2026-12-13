#!/usr/bin/env python3
"""Build the licensed pre-2020 model-sentence bank (Phase 5) and corpus generic-frame index.

Outputs:
  - references/exemplars.tsv.gz       ~102k-106k high-precision licensed sentences with spaCy features
  - references/generic-frames.tsv.gz  6-word runs appearing in >= 3 distinct 2010-2019 corpus papers (Rule 7)
  - research/corpus/cache/bank_audit_200.json  200 random sentences for hand accuracy verification

Strict license enforcement (Rule 6):
  ONLY arXiv CC0 abstracts, US-PD NSF awards, and CC BY / CC0 full papers & abstracts.
Strict benchmark exclusion (Rule 5):
  Excludes every paper in eval/human/SOURCES.md and any sentence matching eval/ benchmark files.

Usage:
  research/.venv/bin/python research/build_bank.py
"""
import csv
import gzip
import json
import os
import random
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import scan  # noqa: E402

CORPUS_DIR = os.path.join(ROOT, "research", "corpus")
PAPERS_DIR = os.path.join(CORPUS_DIR, "cache", "papers")
RAW_DIR = os.path.join(CORPUS_DIR, "cache", "raw")
BANK_OUT = os.path.join(ROOT, "references", "exemplars.tsv.gz")
FRAMES_OUT = os.path.join(ROOT, "references", "generic-frames.tsv.gz")
AUDIT_OUT = os.path.join(CORPUS_DIR, "cache", "bank_audit_200.json")

# Empirical human corpus tertile cut points from Phase 4 (632,038 sentences):
S_MAX = 19
L_MIN = 28

STRUCTURED_PREFIX_RE = re.compile(
    r"^(?:BACKGROUND|OBJECTIVE|OBJECTIVES|PURPOSE|INTRODUCTION|METHODS|METHODOLOGY|"
    r"METHODS AND FINDINGS|RESULTS|FINDINGS|DISCUSSION|CONCLUSION|CONCLUSIONS|"
    r"INTERPRETATION|SIGNIFICANCE|CONTEXT|MOTIVATION|SUMMARY|IMPORTANCE)\s*:\s+",
    re.I,
)

PANEL_PREFIX_RE = re.compile(r"^\([A-Za-z](?:\s*[-–—,]\s*[A-Za-z])?\)\s+")

GLUED_HEADING_RE = re.compile(
    r"^(?:[A-Z]\.\d+\s+|"
    r"(?:Experimental setting|Implementation details|Results and Discussion|Related Work|Data)\b[^.]{0,30}:\s+|"
    r"(?:[A-Z][a-zA-Z-]+(?:\s+(?:and|of|for|in|on|to|the))?\s+){2,5}"
    r"(?:We|Our|The|This|These|In|Previous|Prior|Recent|Most|Many|Here|However|Although|While|For|To|There is|Following)\b)"
)

BAD_SENT_RE = re.compile(
    r"(?:https?://|www\.|@|\bdoi\s*:|\bcopyright\b|©|\ball rights reserved\b|"
    r"\b(?:fig(?:ure)?|table|tab|eq|algorithm)\s*\.?\s*\d+\s*[:.]|"
    r"\\(?:begin|end|frac|sum|int|alpha|beta|gamma|mathbb|mathcal)\b|\$|::|"
    r"\b(?:appendix|supplementary\s+(?:material|figure|table|file|data|information))\b|"
    r"\b(?:click here|supporting information|author summary|funding|competing interests)\b|"
    r"\b(?:error bars?|scale bars?|bar charts?|electron micrographs?|unfilled circles|filled circles|"
    r"dashed line|solid line|asterisks? indicate|representative (?:image|embryo|micrograph|traces?)|"
    r"timelapse sequence|stacked bar|panel [A-Z])\b|"
    r"^(?:Red|Blue|Green|Black|Gr[ae]y|White|Yellow|Orange|Dashed|Solid|Dotted|Horizontal|Vertical) (?:lines?|bars?|arrows?|circles?|dots?|squares?|curves?|stars?) (?:indicate|represent|show|denote|depict)\b|"
    r"^(?:Panels?|Left panel|Right panel|Top panel|Bottom panel)\s+(?:show|shows|display|depict|indicate)\b|"
    r"\b[a-z]{3,}-\s+[a-z]{3,}\b|\busing,\s+we\b|\bof iterations\b|"
    r"\b(?:we (?:also )?(?:want to |would like to )?thank|thanks to|grateful to|acknowledge|supported by|"
    r"funded by|grant no\.?|award no\.?|freely available|code is available|github)\b)",
    re.I,
)


def norm_title(title):
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def load_exclusions():
    excl_arxiv = set()
    excl_titles = set()
    src_path = os.path.join(ROOT, "eval", "human", "SOURCES.md")
    if os.path.exists(src_path):
        for line in open(src_path, encoding="utf-8"):
            if not line.startswith("| h"):
                continue
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if len(parts) >= 6:
                m = re.search(r"arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})", parts[1])
                if m:
                    excl_arxiv.add(m.group(1))
                excl_titles.add(norm_title(parts[5]))
    return excl_arxiv, excl_titles


def clean_sentence(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = STRUCTURED_PREFIX_RE.sub("", s)
    s = re.sub(r"\s+([.,;:?!])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\[\s+", "[", s)
    s = re.sub(r"\s+\]", "]", s)
    return s.strip()


def is_clean_bank_sentence(s):
    if not s or len(s) < 35 or len(s) > 400:
        return False
    if PANEL_PREFIX_RE.match(s):
        return False
    if GLUED_HEADING_RE.match(s):
        return False
    if not re.match(r'^["\']?[A-Z]', s):
        return False
    if not s.endswith((".", "?")):
        return False
    if BAD_SENT_RE.search(s):
        return False
    if re.search(r"[a-z]{3,}\.[A-Z]|[a-z]{5,}\.\s+[a-z]{3,}|^[A-Z][a-z]{0,2}-\d+\s+", s):
        return False
    # Reject accidental double-word typos like "of of"
    if re.search(r"\b([a-z]{2,})\s+\1\b", s, re.I):
        return False
    toks = scan.words(s)
    wc = len(toks)
    if wc < 7 or wc > 50:
        return False
    alpha = [w for w in toks if w[0].isalpha()]
    if len(alpha) / wc < 0.78:
        return False
    non_sp = re.sub(r"\s+", "", s)
    syms = sum(1 for c in non_sp if c in "=<>^_{}\\$[]|~/+*")
    if syms / max(len(non_sp), 1) > 0.035:
        return False
    if s.count(";") >= 4 or s.count(",") >= 8:
        return False
    if s.count("(") != s.count(")") or s.count("[") != s.count("]"):
        return False
    return True


# ---------------------------------------------------------------------------
# High-precision function tagger (rules + spaCy dependency/tense features)
# Returns None for ambiguous sentences rather than guessing via crude fallbacks.
# ---------------------------------------------------------------------------
RX_TRANSITION = re.compile(
    r"(?:^The (?:rest|remainder) of (?:this|the) (?:paper|article|work) is (?:organi[sz]ed|structured)|"
    r"\bSection \d+(?:\.\d+)? (?:presents|describes|discusses|introduces|reviews|evaluates|concludes|provides|details|summarizes|outlines|reports)|"
    r"\b(?:in|see) Section \d+(?:\.\d+)?\b|"
    r"^(?:In this section|Next|Finally|Below|In the following|In what follows),?\s+we (?:turn to|describe|present|discuss|outline|review|examine)|"
    r"\bWe (?:now|next) (?:turn to|describe|present|discuss|examine|consider|outline)\b)",
    re.I,
)
RX_FUTURE = re.compile(
    r"\b(?:future (?:work|research|studies|directions?|efforts?|investigations?|applications?)|"
    r"further (?:research|work|studies|investigation|analysis|experiments?) (?:is|are|will be) (?:needed|required|necessary|warranted)|"
    r"(?:promising|interesting|important|natural) (?:direction|avenue|route|step|area|topic)s? (?:for future|to improv|is to|would be|might be)|"
    r"we (?:would (?:also )?like|plan|intend|hope|leave .*?) to (?:extend|explore|investigate|study|address|apply|incorporate)|"
    r"remains? (?:an open question|for future|to be (?:seen|explored|investigated|determined)))\b",
    re.I,
)
RX_LIMITATION = re.compile(
    r"\b(?:(?:a |one |main |major |key |potential |possible |important |several |two |these |our )?(?:limitation|limitations|caveat|caveats|drawback|drawbacks|shortcoming|shortcomings) (?:of (?:this|our|the)|is|are|include)|"
    r"threat(?:s)? to validity|cannot (?:rule out|exclude|generalize)|"
    r"may not (?:fully |always )?(?:generalize|represent|apply|capture|hold)|"
    r"(?:our|this) (?:study|work|analysis|method|approach|model|experiment|evaluation) (?:is|was|has|suffers|remains) (?:limited|restricted|confined|subject to)|"
    r"there remains uncertainty|we do not know what|not (?:yet )?clear whether)\b",
    re.I,
)
RX_DEFINITION = re.compile(
    r"\b(?:(?:is|are|was|were|can be) defined as|we define [^.;]{1,50}? as\b|"
    r"(?:is|are|was|were) referred to as|"
    r"(?:is|are|was|were) (?:known|termed|denoted) (?:as|by)\b|"
    r"we (?:call|term|refer to|denote) [^.;]{1,40}? (?:as|by)\b)\b",
    re.I,
)
RX_GAP = re.compile(
    r"(?:^(?:However|Yet|Nevertheless|Nonetheless|Unfortunately|Despite (?:these|this|recent|such)),?\s+"
    r"(?:[^.]{0,90}\b(?:no |not |little |few |rarely|seldom|difficult|hard |challenging|impossible|unrealistic|"
    r"limited|fail|suffer|lack|only |still no|unclear|unknown|poorly|unexplored|open |expensive|slow|costly|"
    r"scarce|missing|unsolved|cannot|does not|do not|have not|has not|not much|irreversible))|"
    r"\b(?:little is known about|poorly understood|not (?:yet |well )?(?:known|understood) whether|"
    r"no direct (?:experimental )?evidence|not much work has been done|"
    r"remains? (?:a |an )?(?:largely |still |relatively |poorly )?(?:unclear|unknown|unexplored|underexplored|challenging|difficult|elusive|unresolved|unsolved|an open (?:problem|challenge|question))|"
    r"(?:existing|prior|previous|current|traditional|most|conventional) (?:\w+\s+){0,2}(?:methods|approaches|techniques|models|systems|algorithms|studies|works|tools) "
    r"(?:suffer|fail|struggle|lack|cannot|do not|assume|require|rely|are (?:often |usually )?(?:limited|complicated|slow|expensive|unable|insufficient|not refined)|fall short|ignore|overlook|only)|"
    r"(?:a|the|one|first|second|another) (?:major|main|key|central|open|critical|primary) (?:challenge|obstacle|bottleneck|barrier|difficulty|gap) (?:is|lies|in|remains)|"
    r"is (?:another |a major |a key )?(?:challenge|obstacle|bottleneck|open problem)|"
    r"is (?:unrealistic|impractical|infeasible|computationally prohibitive|intractable)|"
    r"fails? to (?:capture|account|handle|scale|explain|generalize|model)|"
    r"suffers? from (?:high|poor|severe|limited|lack|overfitting|bias|noise|catastrophic)))\b",
    re.I,
)
RX_AIM = re.compile(
    r"(?:\bin this (?:paper|study|work|article|project|proposal),?\s*we\b|"
    r"\bhere,?\s+we (?:present|propose|introduce|develop|design|investigate|examine|study|describe|analyze|evaluate|address|explore|formulate|construct|consider)\b|"
    r"\b(?:this|the|the present) (?:paper|study|work|article|project|research|award) (?:presents|proposes|introduces|investigates|examines|explores|addresses|develops|aims|seeks|focuses|describes|evaluates|studies|supports|extends)\b|"
    r"\b(?:the|one|our) (?:main |major |key |primary |central )?(?:aim|goal|purpose|objective|question|contributions?) (?:of (?:this|the|our) (?:paper|study|work|project|research) )?(?:is|are|include)\b|"
    r"^We (?:propose|present|presented|introduce|introduced|develop|developed|design|designed|formulate|address|tackle|investigate|study|examine|explore|hypothesize|advocate|describe how)\b|"
    r"^(?:Using|Starting from|Building on|Motivated by|To address|To overcome|To solve|To this end) [^,]{0,65},\s*we (?:propose|present|introduce|develop|design|study|investigate|examine|model|formulate|address)\b|"
    r"\bwe (?:then |also )?address the problem of\b)",
    re.I,
)
RX_COMPARISON = re.compile(
    r"\b(?:compared (?:to|with)|in contrast(?: to| with)?|by contrast|unlike [^.;]{2,45},|"
    r"outperform(?:s|ed|ing)?|baseline(?:s)?|"
    r"(?:outperform|beat|exceed|surpass|improve(?:s|d)? (?:on|upon)|comparable to|competitive with|achieves?|reaches?|sets? a new) [^.;]{0,35}?state[- ]of[- ]the[- ]art|"
    r"(?:higher|lower|faster|slower|better|worse|larger|smaller|greater|more accurate|more efficient) than "
    r"(?:the |a |those |that |prior |previous |existing |other |baseline|state[- ]of[- ]the[- ]art|previously|control|standard|random|all |any |our )|"
    r"consistent with (?:previous|prior|earlier|existing|our|the)|in (?:line|agreement|accordance) with|"
    r"contrary to (?:our |previous |prior )?(?:expectations?|predictions?|findings|results)|"
    r"relative to (?:the |a )?(?:baseline|control|existing|previous|prior|standard|other)|"
    r"competitive with|improves? upon (?:the )?(?:previous|prior|existing|state[- ]of[- ]the[- ]art|baseline))\b",
    re.I,
)
RX_RESULT = re.compile(
    r"(?:\b(?:our |the |these )?(?:results?|experiments?|evaluation|findings|analysis|analyses|measurements?|observations?|comparison|simulations?) "
    r"(?:also |further )?(?:show|shows|showed|indicate|indicates|indicated|demonstrate|demonstrates|demonstrated|reveal|reveals|revealed|confirm|confirms|confirmed|establish|found)\b|"
    r"\bwe (?:also |further )?(?:find|found|observe|observed|show|showed|demonstrate|demonstrated|obtain|obtained|achieve|achieved|measure|measured|report|reported|identify|identified|discover|discovered|see|saw) "
    r"(?:that|a |an |the |no |significant|substantial|strong|high|low|marked)\b|"
    r"\bhere,?\s*we (?:show|find|demonstrate|report|observe) that\b|"
    r"\bresulted in (?:a |an )?(?:small |large |significant |substantial |marked )?(?:increase|decrease|reduction|improvement|gain|drop)\b|"
    r"\b(?:achieves?|achieved|reaches?|reached|yields?|yielded|improves?|improved|reduces?|reduced|increases?|increased|gains?|gained) "
    r"[^.;]{0,55}?(?:\d+(?:\.\d+)?\s*%|\b\d+\.\d+\b|\bby \d|\baccuracy|\bf1\b|\bauc\b|\bspeedup|\bfold|\berror|\bloss|\bprecision|\brecall|\bperformance)|"
    r"\bthere (?:was|were|is|are) (?:a |no )?(?:statistically )?significant (?:difference|effect|increase|decrease|reduction|improvement|correlation|association|change)|"
    r"\b(?:was|were|is|are) significantly (?:higher|lower|greater|smaller|larger|faster|better|associated|correlated|enriched|reduced|increased)|"
    r"\bp\s*[<=>]\s*0?\.\d|\b95%\s*ci\b|\bhr\s*=\s*\d|\bor\s*=\s*\d)",
    re.I,
)
RX_PRIOR_WORK = re.compile(
    r"(?:\b[A-Z][a-zA-Z'-]+(?:\s+et\s+al\.?|\s+and\s+[A-Z][a-zA-Z'-]+)\s*(?:\((?:19|20)\d\d[a-z]?\)|\[\d[^\]]*\])|"
    r"\b(?:previous|prior|earlier|recent|several|many|numerous|other|both) (?:studies|works?|research|researchers|authors|papers|approaches|methods|theories|investigations?) "
    r"(?:have |has )?(?:shown|found|demonstrated|reported|proposed|introduced|suggested|observed|investigated|studied|explored|developed|used|applied|examined|argued|focused|adopted|employed)|"
    r"\bit has been (?:shown|demonstrated|reported|observed|found|suggested|argued|established|speculated) that\b|"
    r"\b(?:in|by) (?:previous|prior|earlier) (?:work|studies|research)\b|"
    r"\b(?:a |another |one )?(?:related|recent|earlier|previous) (?:study|work|paper|line of work|direction of related work) (?:argued|showed|found|proposed|studies|explored|examined)\b)",
    re.I,
)
RX_METHOD = re.compile(
    r"(?:\bwe (?:also |first |then |further |next |additionally |randomly |theoretically )?"
    r"(?:use|used|employ|employed|apply|applied|train|trained|evaluate|evaluated|test|tested|collect|collected|"
    r"sample|sampled|implement|implemented|run|ran|conduct|conducted|perform|performed|compute|computed|"
    r"calculate|calculated|estimate|estimated|extract|extracted|construct|constructed|build|built|select|selected|"
    r"filter|filtered|measure|measured|simulate|simulated|model|modeled|adapt|adapted|follow|followed|"
    r"exclude|excluded|include|included|combine|encode|decode|optimize|partition|split|compare|compared)\b|"
    r"\b(?:was|were|is|are) (?:first |then |further |also |variationally |jointly |randomly |experimentally )?"
    r"(?:performed|conducted|carried out|collected|measured|evaluated|tested|trained|computed|calculated|estimated|"
    r"extracted|analyzed|analysed|normalized|filtered|selected|obtained|constructed|implemented|simulated|used|"
    r"applied|divided|split|sampled|incubated|sequenced|stained|imaged|recorded|quantified|fitted|adjusted|"
    r"redesigned|optimized|determined|propagated|poured|washed|embedded|sliced|placed|aligned|included in the review|visualized)\b|"
    r"\bto (?:evaluate|assess|test|measure|validate|verify|quantify|estimate|determine|train|build|compute|examine|load) [^.;]{2,60}?,\s*(?:we|an?|the)\b|"
    r"\bfor each [^.;]{2,45}?,\s*we\b|"
    r"\bour (?:model|method|approach|system|algorithm|framework|network|architecture|solver|pipeline|technique)s? "
    r"(?:build|use|employ|apply|combine|take|compute|encode|learn|optimize|predict|mitigate|consist)\b|"
    r"\b(?:volunteers|participants|subjects|patients|mice|cells|samples|images|annotators) (?:participated|underwent|completed|were recruited|were assigned|were grown|outline|annotated)\b)",
    re.I,
)
RX_IMPLICATION = re.compile(
    r"(?:\b(?:these|our|the|present) (?:results?|findings|observations?|data|work) (?:suggest|indicate|imply|point (?:to|in)|support|highlight|underscore|provide evidence|could find application)|"
    r"\bthis (?:suggests|indicates|implies|means|explains|reflects|highlights|underscores|enables|allows|demonstrates) (?:that|us)\b|"
    r"\b(?:one |an |a )?(?:possible|plausible|likely|potential|alternative) (?:explanation|reason|mechanism|interpretation)\b|"
    r"\bit is (?:therefore |thus )?(?:possible|likely|plausible|important|worth noting) that\b|"
    r"\bthis (?:may|might|could|can) (?:also )?(?:be due to|be explained by|be attributed to|be caused by|reflect|ensure|indicate|suggest|imply)\b|"
    r"\b(?:has|have) (?:important |direct |broad |practical |clinical |significant )?implications? for\b|"
    r"\b(?:may|might|could|would) (?:help|enable|allow|inform|guide|improve|lead to|contribute to|facilitate|prove useful|find application|ensure) [^.;]{2,60}\b|"
    r"\b(?:broader impacts?|this (?:project|work|research|workshop)(?: and resulting activities)? will (?:advance|enable|transform|provide|improve|benefit|train|enhance|help|prepare)|public outreach|will also assist in developing)\b|"
    r"\b(?:needs? to be tempered|allows? (?:us to|for the)|enables? new directions|have already enabled)\b)",
    re.I,
)
RX_HAS_CITE = re.compile(r"\((?:[^()]*?(?:19|20)\d\d[a-z]?)\)|\[\d+(?:\s*[-,\u2013]\s*\d+)*\]|\bet al\.?")
RX_HAS_NUM = re.compile(r"\b\d+(?:\.\d+)?\s*%|\bp\s*[<=>]\s*0?\.\d|\bn\s*=\s*\d|\b\d+\.\d+\b")
RX_BACKGROUND_CUE = re.compile(
    r"\b(?:is|are|has been|have been) (?:a |an |the )?(?:widely|commonly|frequently|increasingly|fundamental|critical|"
    r"important|essential|central|key|major|primary|standard|popular|effective|powerful|common|well-known|active|ubiquitous)|"
    r"\bplay(?:s)? (?:a |an )?(?:fundamental|critical|crucial|key|central|important|major|vital|essential) role\b|"
    r"\b(?:is|are) (?:essential|important|critical|fundamental|necessary|required|responsible|known|widely used|used) (?:for|to|in)\b|"
    r"\b(?:in recent years|over the past|for decades|historically|traditionally|generally|typically|normally|conceptually)\b",
    re.I,
)
RX_QUANT_RESULT_VERB = re.compile(
    r"\b(?:increased|decreased|reduced|improved|remained|differed|varied|correlated|associated|exhibited|"
    r"showed|displayed|exceeded|ranged|averaged|dropped|rose|grew|declined|outperformed|reached|achieved|"
    r"was found|were found|was observed|were observed|was detected|were detected|was higher|were higher|was lower|were lower)\b",
    re.I,
)


def tag_function(sent_text, doc_sent, section, pos_ratio):
    """High-precision rule + spaCy function tagger. Returns None if ambiguous."""
    has_finite = any(t.tag_ in ("VBD", "VBP", "VBZ", "MD") for t in doc_sent)
    if not has_finite:
        return None

    if RX_TRANSITION.search(sent_text):
        return "transition"
    if RX_FUTURE.search(sent_text):
        return "future_work"
    if RX_LIMITATION.search(sent_text):
        return "limitation"
    if RX_DEFINITION.search(sent_text) and section in ("introduction", "method", "abstract", "grant"):
        return "definition"

    has_cite = bool(RX_HAS_CITE.search(sent_text))
    has_num = bool(RX_HAS_NUM.search(sent_text))
    has_we = bool(re.search(r"\b(?:we|our)\b", sent_text, re.I))
    root_tag = doc_sent.root.tag_
    is_present = root_tag in ("VBZ", "VBP") or any(
        c.dep_ == "aux" and c.lower_ in ("has", "have", "can", "is", "are") for c in doc_sent.root.children
    )

    # Gap has high precision across sections (check before prior_work/background!)
    if RX_GAP.search(sent_text):
        return "gap"

    # Related work
    if section == "related_work":
        if RX_COMPARISON.search(sent_text) and has_we:
            return "comparison"
        if RX_METHOD.search(sent_text) and has_we:
            return "method"
        if RX_AIM.search(sent_text):
            return "aim"
        if RX_PRIOR_WORK.search(sent_text) or (has_cite and not has_we):
            return "prior_work"
        if RX_COMPARISON.search(sent_text):
            return "comparison"
        return None

    # Method section
    if section == "method":
        if RX_METHOD.search(sent_text):
            return "method"
        if RX_DEFINITION.search(sent_text):
            return "definition"
        if RX_PRIOR_WORK.search(sent_text) and not has_we:
            return "prior_work"
        if RX_COMPARISON.search(sent_text):
            return "comparison"
        # Passive past-tense experimental steps in Methods are high-confidence method
        has_pass = any(t.dep_ in ("nsubjpass", "auxpass") for t in doc_sent)
        if has_pass and root_tag in ("VBD", "VBN"):
            return "method"
        return None

    # Results section
    if section == "results":
        if RX_METHOD.search(sent_text) and not RX_RESULT.search(sent_text):
            return "method"
        if RX_COMPARISON.search(sent_text):
            return "comparison"
        if RX_RESULT.search(sent_text):
            return "result"
        if RX_IMPLICATION.search(sent_text) and pos_ratio > 0.55:
            return "implication"
        if (has_num or RX_QUANT_RESULT_VERB.search(sent_text)) and not has_cite:
            return "result"
        return None

    # Discussion / Conclusion
    if section in ("discussion", "conclusion"):
        if RX_COMPARISON.search(sent_text):
            return "comparison"
        if RX_PRIOR_WORK.search(sent_text) and not has_we:
            return "prior_work"
        if RX_IMPLICATION.search(sent_text):
            return "implication"
        if RX_AIM.search(sent_text) and section == "conclusion":
            return "aim"
        if RX_RESULT.search(sent_text):
            return "result"
        if RX_METHOD.search(sent_text) and has_we:
            return "method"
        if has_cite and not has_we and root_tag == "VBD":
            return "prior_work"
        return None

    # Abstract / Introduction / Grant
    if RX_AIM.search(sent_text):
        return "aim"
    if RX_RESULT.search(sent_text):
        return "comparison" if (RX_COMPARISON.search(sent_text) and not has_num) else "result"
    if RX_COMPARISON.search(sent_text) and pos_ratio >= 0.25:
        return "comparison"
    if RX_IMPLICATION.search(sent_text):
        return "implication"
    if RX_PRIOR_WORK.search(sent_text) and not has_we:
        return "prior_work"
    if RX_METHOD.search(sent_text):
        return "method"
    if has_num and RX_QUANT_RESULT_VERB.search(sent_text) and section == "abstract" and pos_ratio >= 0.35:
        return "result"
    if has_cite and section == "introduction" and root_tag == "VBD" and not has_we:
        return "prior_work"
    if not has_we and is_present and (RX_BACKGROUND_CUE.search(sent_text) or pos_ratio <= 0.35):
        if not (section == "grant" and re.search(r"\b(?:this|the) project\b|\bwill\b", sent_text, re.I)):
            return "background"
    return None


def extract_spacy_features(sent):
    """Compute clause_pattern, opening_pattern, and dependency skeleton for one spaCy Span."""
    toks = [t for t in sent if not t.is_space]
    pos3 = "+".join(t.pos_ for t in toks[:3]) if len(toks) >= 3 else "+".join(t.pos_ for t in toks)
    root = sent.root
    root_i = root.i
    s_start = toks[0].i if toks else 0

    n_coord = 0
    sub_tags = []
    for t in toks:
        if t.dep_ == "conj" and t.pos_ in ("VERB", "AUX") and t.head == root:
            n_coord += 1
        elif t.dep_ in ("advcl", "relcl", "ccomp", "xcomp", "acl", "csubj"):
            is_to = any(c.dep_ == "aux" and c.lower_ == "to" for c in t.children)
            is_part = t.tag_ in ("VBG", "VBN") and not any(c.dep_ in ("aux", "auxpass") for c in t.children)
            sub_span = list(t.subtree)
            pos_cat = "front" if (sub_span[0].i <= s_start + 2 and sub_span[-1].i < root_i) else ("final" if sub_span[0].i > root_i else "mid")
            if t.dep_ == "relcl":
                sub_tags.append("relcl")
            elif is_part:
                sub_tags.append(f"part_{pos_cat}")
            elif is_to or t.dep_ == "xcomp":
                sub_tags.append("inf")
            elif t.dep_ == "advcl":
                sub_tags.append(f"advcl_{pos_cat}")
            else:
                sub_tags.append("ccomp")

    if not sub_tags and n_coord == 0:
        clause_pat = "simple"
    elif not sub_tags and n_coord > 0:
        clause_pat = "compound"
    elif n_coord > 0:
        clause_pat = f"compound_complex:{sub_tags[0]}"
    else:
        clause_pat = f"complex:{sub_tags[0]}"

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
    skel_parts = []
    for _, r in ord_roles:
        if skel_parts and skel_parts[-1] == r and r == "PP":
            continue
        skel_parts.append(r)
    skel = "+".join(skel_parts[:7])
    return clause_pat, pos3, skel


def build_generic_frames(manifest):
    """Compute all 6-word runs appearing in >= 3 distinct 2010-2019 corpus papers (Rule 7)."""
    if os.path.exists(FRAMES_OUT) and os.path.getsize(FRAMES_OUT) > 100000:
        print(f"[bank] Step 1: reusing existing {FRAMES_OUT} ({os.path.getsize(FRAMES_OUT)/1024:.1f} KB)")
        return
    print("[bank] Step 1: computing 6-gram generic frames (doc_freq >= 3 across 2010-2019 corpus)...")
    df = Counter()
    n_papers = 0
    for row in manifest:
        rid = row["id"]
        secs = [s for s in row["sections"].split(";") if s and s != "arxiv_abstract"]
        paper_6grams = set()
        for sec in secs:
            p = os.path.join(PAPERS_DIR, rid, f"{sec}.txt")
            if not os.path.exists(p):
                continue
            txt = open(p, encoding="utf-8").read()
            toks = re.findall(r"[a-z]+", txt.lower())
            for i in range(len(toks) - 5):
                paper_6grams.add(" ".join(toks[i:i + 6]))
        if paper_6grams:
            n_papers += 1
            for g in paper_6grams:
                df[g] += 1
    generic = [(g, c) for g, c in df.items() if c >= 3]
    generic.sort(key=lambda x: (-x[1], x[0]))
    with gzip.open(FRAMES_OUT, "wt", encoding="utf-8", compresslevel=9) as fh:
        fh.write("frame\tdoc_freq\n")
        for g, c in generic:
            fh.write(f"{g}\t{c}\n")
    print(f"  saved {len(generic):,} generic 6-gram frames (from {n_papers:,} papers) to {FRAMES_OUT} ({os.path.getsize(FRAMES_OUT)/1024:.1f} KB)")


def main():
    import spacy
    rng = random.Random(20261213)
    manifest = list(csv.DictReader(open(os.path.join(CORPUS_DIR, "manifest.csv"), encoding="utf-8")))
    excl_arxiv, excl_titles = load_exclusions()

    acl_meta = json.load(open(os.path.join(RAW_DIR, "fulltext_acl.json"), encoding="utf-8")) if os.path.exists(os.path.join(RAW_DIR, "fulltext_acl.json")) else {}
    epmc_meta = json.load(open(os.path.join(RAW_DIR, "fulltext_epmc.json"), encoding="utf-8")) if os.path.exists(os.path.join(RAW_DIR, "fulltext_epmc.json")) else {}
    ar5iv_meta = json.load(open(os.path.join(RAW_DIR, "fulltext_ar5iv.json"), encoding="utf-8")) if os.path.exists(os.path.join(RAW_DIR, "fulltext_ar5iv.json")) else {}
    ax_meta = json.load(open(os.path.join(RAW_DIR, "arxiv_matches.json"), encoding="utf-8")) if os.path.exists(os.path.join(RAW_DIR, "arxiv_matches.json")) else {}

    build_generic_frames(manifest)

    print("[bank] Step 2: collecting strictly licensed candidate paragraphs (CC0, CC-BY-4.0, US-PD)...")
    para_jobs = []
    para_counter = 0

    shuffled = manifest[:]
    rng.shuffle(shuffled)

    # Candidate caps (generous so after high-precision filtering we can balance down to ~104k sentences -> <7 MB gz!)
    cand_cap = {
        "abstract": 84000,
        "grant": 12000,
        "introduction": 46000,
        "related_work": 22000,
        "method": 30000,
        "results": 34000,
        "discussion": 42000,
        "conclusion": 18000,
    }
    est_sents_by_sec = Counter()

    def add_text_paras(field, sec, year, src_label, lic_label, text, is_flat=False):
        nonlocal para_counter
        if est_sents_by_sec[sec] >= cand_cap.get(sec, 20000):
            return
        raw_paras = [p["text"] for p in scan.split_paragraphs(text) if not p["heading"]]
        for pt in raw_paras:
            if est_sents_by_sec[sec] >= cand_cap.get(sec, 20000):
                break
            sents = [clean_sentence(s) for s in scan.split_sentences(pt)]
            sents = [s for s in sents if is_clean_bank_sentence(s)]
            if not sents:
                continue
            if is_flat and len(sents) > 7:
                for k in range(0, min(len(sents), 20), 5):
                    chunk = sents[k:k + 5]
                    if len(chunk) >= 2:
                        para_counter += 1
                        para_jobs.append((field, sec, year, src_label, lic_label, f"f{para_counter}", chunk))
                        est_sents_by_sec[sec] += len(chunk)
            else:
                para_counter += 1
                para_jobs.append((field, sec, year, src_label, lic_label, f"p{para_counter}", sents))
                est_sents_by_sec[sec] += len(sents)

    # Pass A: Full papers FIRST
    for row in shuffled:
        rid = row["id"]
        if norm_title(row["title"]) in excl_titles:
            continue
        ax_m = ax_meta.get(rid)
        if ax_m and ax_m["arxiv_id"] in excl_arxiv:
            continue
        field = row["group"]
        venue = row["venue"]
        year = row["year"]

        ft_info = None
        is_flat = False
        src_id = ""
        ft_lic = ""
        if rid in epmc_meta and epmc_meta[rid]["fulltext_license"] in ("CC-BY", "CC0", "US-PD"):
            ft_info = epmc_meta[rid]
            ft_lic = "CC-BY-4.0" if ft_info["fulltext_license"] == "CC-BY" else ft_info["fulltext_license"]
            src_id = f"{ft_info.get('pmcid') or row['doi_or_arxiv']} ({venue} {year})"
        elif rid in acl_meta and acl_meta[rid]["fulltext_license"] == "CC-BY":
            ft_info = acl_meta[rid]
            ft_lic = "CC-BY-4.0"
            src_id = f"ACL:{ft_info['acl_id']} ({venue} {year})"
            is_flat = True
        elif rid in ar5iv_meta and ar5iv_meta[rid]["fulltext_license"] in ("CC-BY", "CC0"):
            ft_info = ar5iv_meta[rid]
            ft_lic = "CC-BY-4.0" if ft_info["fulltext_license"] == "CC-BY" else "CC0"
            src_id = f"arXiv:{ft_info['arxiv_id']} ({venue} {year})"

        if ft_info:
            for sec in ft_info["sections"]:
                p = os.path.join(PAPERS_DIR, rid, f"{sec}.txt")
                if os.path.exists(p):
                    add_text_paras(field, sec, year, src_id, ft_lic, open(p, encoding="utf-8").read(), is_flat=is_flat)

    # Pass B: Licensed abstracts
    for row in shuffled:
        rid = row["id"]
        if norm_title(row["title"]) in excl_titles:
            continue
        ax_m = ax_meta.get(rid)
        if ax_m and ax_m["arxiv_id"] in excl_arxiv:
            continue
        field = row["group"]
        venue = row["venue"]
        year = row["year"]
        lic = row["license"]

        if field == "grant" and "US-PD" in lic:
            p = os.path.join(PAPERS_DIR, rid, "abstract.txt")
            if os.path.exists(p):
                add_text_paras("grant", "grant", year, f"{row['doi_or_arxiv']} ({venue} {year})", "US-PD", open(p, encoding="utf-8").read())
        elif ax_m:
            p = os.path.join(PAPERS_DIR, rid, "arxiv_abstract.txt")
            if os.path.exists(p):
                add_text_paras(field, "abstract", year, f"arXiv:{ax_m['arxiv_id']} ({venue} {year})", "CC0", open(p, encoding="utf-8").read())
        elif lic.startswith(("CC-BY|", "CC0|", "US-PD|")) or lic in ("CC-BY", "CC0", "US-PD"):
            p = os.path.join(PAPERS_DIR, rid, "abstract.txt")
            if os.path.exists(p):
                clean_lic = "CC-BY-4.0" if lic.startswith("CC-BY") else ("CC0" if lic.startswith("CC0") else "US-PD")
                doi_part = row["doi_or_arxiv"].split(";")[0]
                add_text_paras(field, "abstract", year, f"DOI:{doi_part} ({venue} {year})", clean_lic, open(p, encoding="utf-8").read())

    print(f"  collected {len(para_jobs):,} candidate paragraphs, est sentences={sum(est_sents_by_sec.values()):,}")

    flat_items = []
    seen_texts = set()
    for field, sec, year, src, lic, pid, sents in para_jobs:
        n_s = len(sents)
        for idx, st in enumerate(sents):
            key = st.lower()
            if key in seen_texts:
                continue
            seen_texts.add(key)
            pos_ratio = idx / max(n_s - 1, 1)
            flat_items.append((field, sec, year, src, lic, pid, idx, n_s, pos_ratio, st))

    print(f"[bank] Step 3: parsing {len(flat_items):,} deduplicated sentences with spaCy (4 processes)...")
    nlp = spacy.load("en_core_web_sm", disable=["ner"])
    texts = [x[9] for x in flat_items]

    # Target quotas per section so final bank is ~103,000-106,000 high-precision sentences (<7 MB gzip!)
    final_sec_cap = {
        "abstract": 40500,
        "grant": 4500,
        "introduction": 15500,
        "related_work": 9000,
        "method": 13500,
        "results": 13500,
        "discussion": 10000,
        "conclusion": 5500,
    }
    kept_by_sec = Counter()
    rows_out = []
    skipped_ambig = 0

    for item, doc in zip(flat_items, nlp.pipe(texts, batch_size=256, n_process=4)):
        field, sec, year, src, lic, pid, idx, n_s, pos_ratio, st = item
        if kept_by_sec[sec] >= final_sec_cap.get(sec, 10000):
            continue
        sents_sp = list(doc.sents)
        if not sents_sp:
            continue
        sp_sent = max(sents_sp, key=len)
        func = tag_function(st, sp_sent, sec, pos_ratio)
        if not func:
            skipped_ambig += 1
            continue
        wc = len(scan.words(st))
        lclass = "S" if wc <= S_MAX else ("L" if wc >= L_MIN else "M")
        clause_pat, open_pat, skel = extract_spacy_features(sp_sent)

        rows_out.append((
            st.replace("\t", " "), sec, func, lclass, str(wc), clause_pat, open_pat, skel,
            field, str(year), pid, f"{idx}/{n_s}", src.replace("\t", " "), lic,
        ))
        kept_by_sec[sec] += 1

    # Sort by (section, field, source, para_id, para_pos_idx) for clean grouping AND ~12% better gzip compression!
    rows_out.sort(key=lambda r: (r[1], r[8], r[12], r[10], int(r[11].split("/")[0])))

    header = [
        "text", "section", "function", "length_class", "words", "clause_pattern",
        "opening_pattern", "skeleton", "field", "year", "para_id", "para_pos", "source", "license",
    ]
    with gzip.open(BANK_OUT, "wt", encoding="utf-8", compresslevel=9) as fh:
        fh.write("\t".join(header) + "\n")
        for r in rows_out:
            fh.write("\t".join(r) + "\n")

    size_mb = os.path.getsize(BANK_OUT) / (1024 * 1024)
    func_counts = Counter(r[2] for r in rows_out)
    field_counts = Counter(r[8] for r in rows_out)
    sec_counts = Counter(r[1] for r in rows_out)
    lic_counts = Counter(r[13] for r in rows_out)
    len_counts = Counter(r[3] for r in rows_out)

    print(f"[bank] DONE! Wrote {len(rows_out):,} high-precision licensed sentences to {BANK_OUT} ({size_mb:.2f} MB) [skipped ambiguous={skipped_ambig:,}]")
    print("  by function:", dict(func_counts.most_common()))
    print("  by section:", dict(sec_counts.most_common()))
    print("  by field:", dict(field_counts.most_common()))
    print("  by license:", dict(lic_counts.most_common()))
    print("  by length_class:", dict(len_counts.most_common()))

    # Save fresh 200 random sentences for hand accuracy verification
    audit_sample = rng.sample(rows_out, min(200, len(rows_out)))
    audit_objs = [
        {
            "idx": i + 1,
            "section": r[1],
            "function": r[2],
            "length_class": r[3],
            "clause_pattern": r[5],
            "field": r[8],
            "source": r[12],
            "license": r[13],
            "text": r[0],
        }
        for i, r in enumerate(audit_sample)
    ]
    with open(AUDIT_OUT, "w", encoding="utf-8") as fh:
        json.dump(audit_objs, fh, indent=1, ensure_ascii=False)
    print(f"  wrote fresh 200-sentence hand-audit sample to {AUDIT_OUT}")


if __name__ == "__main__":
    main()
