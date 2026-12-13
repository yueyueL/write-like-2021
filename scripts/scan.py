#!/usr/bin/env python3
"""Scan academic prose for AI-writing tells. Standard library only (Python 3.8+).

Usage:
  python3 scripts/scan.py draft.tex                         # tells, sentence statistics, tell index
  python3 scripts/scan.py revised.tex --original draft.tex  # adds fidelity and overlap checks
  python3 scripts/scan.py revised.tex --original draft.tex --notes my_notes.md   # flags numbers and names from nowhere
  python3 scripts/scan.py corrected.md --original draft.md  # after proofreading: share of words changed
  python3 scripts/scan.py --profile my_2021_paper.tex       # voice statistics for a voice profile
  cat draft.md | python3 scripts/scan.py -                  # read from standard input

Options:
  --json             print machine-readable output
  --fail-above N     exit with status 1 when the tell index is above N (for CI or pre-commit)
  --format FMT       force input format: tex, md, or txt (default: from the file extension)

The scanner lists candidates, not verdicts. A hit is a place to read, not an error.
The tell index is a density of AI-writing tells; it is not an AI detector score.
It also lists common usage slips (such as "discuss about" or "despite of") for the author to fix by hand;
these are not AI tells and do not count toward the tell index.
"""
import argparse
import difflib
import json
import math
import re
import statistics
import sys
from collections import Counter

# ---------------------------------------------------------------------------
# Watch lists. Keep in sync with references/vocabulary.md.
# Each entry: (label, regex). Regexes are matched case-insensitively.
# ---------------------------------------------------------------------------

TIER1 = [
    ("delve", r"\bdelv(?:e|es|ed|ing)\b"),
    ("underscore", r"\bunderscor(?:e|es|ed|ing)\b"),
    ("showcase", r"\bshowcas(?:e|es|ed|ing)\b"),
    ("intricate", r"\bintricat(?:e|ely)\b|\bintricacies\b"),
    ("meticulous", r"\bmeticulous(?:ly)?\b"),
    ("commendable", r"\bcommendabl[ey]\b"),
    ("pivotal", r"\bpivotal\b"),
    ("realm", r"\brealms?\b"),
    ("garner", r"\bgarner(?:s|ed|ing)?\b"),
    ("boast", r"\bboast(?:s|ed|ing)?\b"),
    ("groundbreaking", r"\bground-?breaking\b"),
    ("tapestry", r"\btapestr(?:y|ies)\b"),
    ("testament", r"\btestament\b"),
    ("invaluable", r"\binvaluable\b"),
    ("noteworthy", r"\bnoteworthy\b"),
    ("unwavering", r"\bunwavering\b"),
    ("seamless", r"\bseamless(?:ly)?\b"),
    ("multifaceted", r"\bmulti-?faceted\b"),
    ("interplay", r"\binterplay\b"),
    ("burgeoning", r"\bburgeoning\b"),
    ("uncharted", r"\buncharted\b"),
    ("unveil", r"\bunveil(?:s|ed|ing)?\b"),
    ("harness", r"\bharness(?:es|ed|ing)?\b"),
    ("unlock", r"\bunlock(?:s|ed|ing)?\b"),
    ("cutting-edge", r"\bcutting[- ]edge\b"),
    ("transformative", r"\btransformative\b"),
    ("holistic", r"\bholistic(?:ally)?\b"),
    ("synergy", r"\bsynerg(?:y|ies|istic|istically)\b"),
    ("revolutionize", r"\brevolutioni[sz](?:e|es|ed|ing)\b"),
    ("paramount", r"\bparamount\b"),
    ("ever-evolving", r"\bever-(?:evolving|changing|growing)\b"),
    ("endeavor", r"\bendeavou?rs?\b"),
    ("embark", r"\bembark(?:s|ed|ing)?\b"),
    ("elevate", r"\belevat(?:e|es|ing)\b"),
    ("bolster", r"\bbolster(?:s|ed|ing)?\b"),
    ("foster", r"\bfoster(?:s|ed|ing)?\b"),
    ("navigate (figurative)", r"\bnavigat(?:e|es|ing) (?:the|these|this|complex|challenges)\b"),
    ("landscape (figurative)", r"\b(?:evolving|research|current|digital|technological|rapidly changing|competitive) landscape\b"),
    ("nuanced", r"\bnuanced?\b"),
]

TIER2 = [
    ("crucial", r"\bcrucial(?:ly)?\b"),
    ("key (adj.)", r"\bkey (?:role|factor|challenge|insight|component|aspect|contribution|finding|driver|area)s?\b"),
    ("notably", r"\bnotabl[ey]\b"),
    ("additionally", r"\badditionally\b"),
    ("comprehensive", r"\bcomprehensive(?:ly)?\b"),
    ("robust", r"\brobust(?:ly|ness)?\b"),
    ("leverage", r"\bleverag(?:e|es|ed|ing)\b"),
    ("enhance", r"\benhanc(?:e|es|ed|ing|ement|ements)\b"),
    ("facilitate", r"\bfacilitat(?:e|es|ed|ing)\b"),
    ("utilize", r"\bunderutili[sz]\w*|\butili[sz](?:e|es|ed|ing|ation)\b"),
    ("novel", r"\bnovel\b"),
    ("significant(ly)", r"\bsignificant(?:ly)?\b"),
    ("remarkable", r"\bremarkabl[ey]\b"),
    ("profound", r"\bprofound(?:ly)?\b"),
    ("valuable", r"\bvaluable\b"),
    ("insights", r"\binsights?\b"),
    ("potential", r"\bpotential(?:ly)?\b"),
    ("diverse", r"\bdiverse\b"),
    ("various", r"\bvarious\b"),
    ("particularly", r"\bparticularly\b"),
    ("ultimately", r"\bultimately\b"),
    ("thereby", r"\bthereby\b"),
    ("streamline", r"\bstreamlin(?:e|es|ed|ing)\b"),
    ("empower", r"\bempower(?:s|ed|ing)?\b"),
    ("advancements", r"\badvancements?\b"),
    ("align", r"\balign(?:s|ed|ing)? (?:with|closely)\b"),
    ("vital", r"\bvital\b"),
    ("essential", r"\bessential\b"),
    ("emerging/emerged", r"\bhas emerged\b|\bhave emerged\b|\bemerging as\b"),
    ("promising", r"\bpromising\b"),
    ("compelling", r"\bcompelling\b"),
    ("intriguing", r"\bintriguing(?:ly)?\b"),
    ("furthermore", r"\bfurthermore\b"),
    ("moreover", r"\bmoreover\b"),
    ("plays a role", r"\bplays? an? (?:\w+ )?role\b"),
    ("in the context of", r"\bin the context of\b"),
    ("a wide range of", r"\ba (?:wide|broad|diverse) (?:range|array|variety|spectrum) of\b"),
]

PHRASES = [
    # (category, label, regex)
    ("frame", "In recent years ...", r"\bin recent years\b|\bover the past (?:few )?(?:years|decade)\b", 1.5),
    ("frame", "With the rapid development of ...", r"\bwith the (?:rapid|fast|swift) (?:development|advancement|growth|evolution|progress)\b", 1.5),
    ("frame", "has attracted/garnered attention", r"\b(?:attracted|garnered|received|gained|drawn) (?:\w+ ){0,2}(?:attention|interest)\b", 1.5),
    ("frame", "has emerged as a promising ...", r"\bemerged as an? (?:\w+ )?(?:promising|powerful|transformative|key|critical|important|viable)\b", 2),
    ("frame", "plays a crucial/pivotal role", r"\bplays? an? (?:crucial|pivotal|vital|key|critical|central|significant|important) role\b", 2.5),
    ("frame", "existing methods still face challenges", r"\b(?:existing|current|prior|previous|traditional) (?:methods|approaches|techniques|works|solutions|tools|studies) (?:still )?(?:suffer|face|struggle|fall short|remain)\b", 1.5),
    ("frame", "remains (largely) unexplored", r"\bremains? (?:largely |relatively |still )?(?:unexplored|underexplored|under-explored|understudied|poorly understood|an open (?:question|challenge|problem))\b", 1.5),
    ("frame", "To bridge/address this gap ...", r"\bto (?:bridge|fill|address|close|tackle) (?:this|these|the) (?:gap|gaps|challenge|challenges|limitation|limitations|issue|issues)\b", 2),
    ("frame", "we propose a novel ...", r"\bwe (?:propose|present|introduce) an? novel\b", 1),
    ("frame", "a growing body of ...", r"\ba growing (?:body|number) of\b", 1.5),
    ("frame", "in the realm/era of", r"\bin the (?:realm|era|age|landscape|domain) of\b", 2),
    ("hype", "extensive/comprehensive experiments", r"\b(?:extensive|comprehensive|thorough|exhaustive) (?:experiments|experimentation|evaluations?|empirical (?:study|studies|analysis))\b", 1.5),
    ("hype", "significantly outperforms SOTA", r"\b(?:significantly|substantially|considerably|consistently) outperform(?:s|ed|ing)?\b", 1),
    ("hype", "state-of-the-art", r"\bstate[- ]of[- ]the[- ]art\b", 0.5),
    ("hype", "unprecedented / paradigm shift", r"\bunprecedented\b|\bparadigm shift\b|\bgame[- ]chang(?:er|ing)\b", 2),
    ("significance", "sheds light on", r"\bshed(?:s|ding)? (?:new )?light on\b", 3),
    ("significance", "paves the way", r"\bpav(?:e|es|ed|ing) the way\b", 3),
    ("significance", "opens new avenues", r"\bopen(?:s|ed|ing)? (?:up )?(?:new|exciting|promising) (?:avenues|directions|possibilities|opportunities|doors)\b", 3),
    ("significance", "profound/far-reaching implications", r"\b(?:profound|far-reaching|important|significant|broad) implications\b", 2.5),
    ("significance", "valuable insights", r"\b(?:valuable|key|crucial|important|deep|deeper|new|novel) insights? (?:into|on)\b", 2.5),
    ("significance", "a deeper understanding", r"\ba (?:deeper|better|more nuanced|more comprehensive|fuller) understanding\b", 2),
    ("significance", "holds great promise", r"\bholds? (?:great|significant|considerable|tremendous|immense) (?:promise|potential)\b", 3),
    ("significance", "lays the groundwork", r"\blay(?:s|ing)? the (?:groundwork|foundation)\b", 2),
    ("significance", "Future work should explore", r"\bfuture (?:work|research|studies) (?:should|could|may|might|will|can) (?:explore|investigate|examine|focus|address|consider|extend)\b", 1.5),
    ("closer", "These findings underscore/highlight", r"\b(?:these|our|the) (?:findings|results|observations) (?:underscore|highlight|emphasi[sz]e|demonstrate|illustrate|reveal|suggest) the (?:importance|need|value|potential|necessity)\b", 3),
    ("closer", "This highlights/underscores ...", r"\bthis (?:highlights|underscores|emphasi[sz]es|demonstrates|illustrates|reinforces)\b", 2.5),
    ("closer", "Taken together / Overall / In summary", r"(?:^|[.!?]\s+)(?:taken together|overall|in summary|to summari[sz]e|in conclusion|collectively|ultimately),", 1.5),
    ("signpost", "It is worth noting / important to note", r"\bit (?:is|should be) (?:worth noting|important to note|noteworthy|worth mentioning|noted)\b", 2),
    ("signpost", "In this section/paper, we will ...", r"\bin this (?:section|subsection|chapter|paper|work|study),? we (?:will )?(?:discuss|describe|present|explore|delve|examine|introduce|outline)\b", 1),
    ("signpost", "As mentioned above", r"\bas (?:mentioned|discussed|noted|stated|described) (?:above|earlier|previously|before)\b", 1),
    ("signpost", "The rest of this paper is organized", r"\bthe (?:rest|remainder) of (?:this|the) (?:paper|article|work) is (?:organi[sz]ed|structured)\b", 0.5),
    ("contrib", "contributions are threefold", r"\b(?:contributions?|this paper|our work|we make) (?:are|is|has|makes)? ?(?:two|three|four)fold\b|\bthreefold\b|\bour (?:main |key |primary )?contributions (?:are|include|can be summari[sz]ed)\b", 2),
    ("contrib", "three key respects/aspects", r"\b(?:three|two|four) (?:key|main|major|critical|important|primary|distinct) (?:respects|aspects|ways|dimensions|components|challenges|contributions|pillars)\b", 2.5),
    ("contrast", "not only ... but also", r"\bnot only\b[^.;]{0,200}?\bbut (?:also|rather)\b", 2.5),
    ("contrast", "not just / not merely", r"\bnot (?:just|merely|simply) (?:a|an|about|the)\b", 2),
    ("contrast", "On one hand / On the other hand", r"\bon (?:the )?one hand\b", 2),
    ("contrast", "rather than (contrast)", r"\brather than (?:simply|merely|just|relying)\b", 1.5),
    ("reveal", "The key insight is:", r"\bthe (?:key|main|real|core|central|crucial) (?:insight|idea|point|question|issue|challenge|takeaway|finding|lesson)(?: here)?(?: is)?:", 3),
    ("reveal", "The result? / The answer?", r"\bthe (?:result|answer|catch|reason|problem|outcome)\?", 3),
    ("hedge", "stacked hedge", r"\b(?:may|might|could|can) (?:potentially|possibly|perhaps|conceivably|plausibly)\b|\b(?:potentially|possibly) (?:may|might|could)\b|\bmay (?:possibly|perhaps)\b", 2),
    ("hedge", "suggest(s) that ... may", r"\bsuggest(?:s|ed|ing)? that [^.;]{0,80}?\b(?:may|might|could)\b", 1),
    ("verb", "serves as / stands as", r"\b(?:serves?|served|serving|stands?|stood|standing) as\b", 1),
    ("attrib", "studies have shown", r"\b(?:studies|research|researchers|experts|scholars|many works|prior work|previous studies|numerous studies|several studies|literature) (?:has |have )?(?:shown|suggested|argued|demonstrated|found|indicated|reported|highlighted)\b", 1.5),
    ("limit", "may not (fully) represent/generalize", r"\bmay not (?:fully )?(?:represent|capture|generali[sz]e|reflect|be representative)\b", 1.5),
    ("limit", "limitations list opener", r"\b(?:our|this) (?:study|work|paper|analysis) has (?:several|some|a few|certain) limitations\b", 1),
    ("proposal", "address a critical gap", r"\baddress(?:es|ing)? (?:a|this|the) (?:critical|significant|important|key|major|pressing) (?:gap|need|challenge)\b", 2.5),
    ("proposal", "at the forefront", r"\bat the forefront\b|\bworld-class\b|\bworld-leading\b", 2.5),
    ("proposal", "industry, government, and the community", r"\b(?:industry|government)s?,? (?:government|industry|academia)s?,? and (?:the )?(?:broader |wider )?(?:community|society|public)\b", 3),
    ("proposal", "pressing challenge of our time", r"\b(?:most )?pressing (?:challenges?|issues?|problems?)(?: of our time)?\b", 2),
    ("fellowship", "passion ignited/sparked", r"\bmy passion\b|\bpassion for\b|\b(?:ignited|sparked|fueled|fuelled) (?:my|a) (?:interest|curiosity|passion)\b", 2.5),
    ("fellowship", "journey", r"\b(?:academic|research|professional|personal) journey\b|\bmy journey\b", 2.5),
    ("fellowship", "uniquely positioned", r"\buniquely (?:positioned|placed|qualified|suited)\b", 3),
    ("fellowship", "privilege of", r"\b(?:had|have) the (?:privilege|honou?r|opportunity) (?:of|to)\b", 2),
    ("fellowship", "next generation", r"\b(?:fostering|nurturing|training|inspiring|mentoring) the next generation\b", 2.5),
    ("fellowship", "meaningful impact", r"\bmeaningful (?:impact|contributions?|change|difference)\b|\bmake an? (?:lasting|real|tangible) (?:impact|difference)\b", 2.5),
    ("fellowship", "I am committed to", r"\bI am (?:deeply |truly )?(?:committed|dedicated|passionate|eager|excited)\b", 2),
    ("rebuttal", "sincerely thank the reviewer", r"\b(?:sincerely|deeply|greatly) (?:thank|appreciate)\b|\b(?:insightful|thoughtful|valuable|constructive) (?:comments?|feedback|suggestions?)\b", 1.5),
    ("chatbot", "chatbot residue", r"\b(?:certainly!|of course!|great question|i hope this helps|as an ai\b|let me know if|feel free to|here is (?:a|an|the) (?:revised|rewritten|polished|improved))|\[insert[^\]]*\]", 6),
]

TAIL_VERBS = (
    "highlighting|underscoring|demonstrating|showcasing|emphasi[sz]ing|indicating|suggesting|reflecting|revealing|"
    "enabling|leading|paving|providing|ensuring|making|allowing|resulting|contributing|offering|fostering|facilitating|"
    "signaling|signalling|marking|illustrating|confirming|supporting|positioning|setting|laying|opening|shaping|driving|"
    "bridging|reinforcing|yielding|thereby"
)
TAIL_RE = re.compile(r",\s+(?:thus\s+|thereby\s+|ultimately\s+)?(?:" + TAIL_VERBS + r")\b", re.I)

ZOMBIE_RE = re.compile(
    r"\b(?:conduct(?:s|ed|ing)?|perform(?:s|ed|ing)?|carr(?:y|ies|ied|ying) out|provid(?:e|es|ed|ing)|undertak(?:e|es|en|ing)|"
    r"mak(?:e|es|ing)|made|giv(?:e|es|ing)|gave|offer(?:s|ed|ing)?)\s+(?:an?|the)\s+(?:\w+\s+)?(?:analysis|evaluation|assessment|"
    r"investigation|examination|exploration|comparison|description|implementation|enhancement|improvement|reduction|"
    r"utilization|utilisation|overview|review|discussion)\s+of\b|\bthe\s+(?:utili[sz]ation|enhancement|implementation|"
    r"facilitation|optimi[sz]ation|establishment|realization|realisation)\s+of\b",
    re.I,
)

ADDITIVE_OPENERS = [
    "furthermore", "moreover", "additionally", "in addition", "also", "notably", "importantly", "crucially",
    "interestingly", "remarkably", "significantly", "specifically", "indeed", "besides",
]
RELATION_OPENERS = [
    "however", "thus", "therefore", "hence", "consequently", "as a result", "in contrast", "by contrast",
    "conversely", "for example", "for instance", "because", "although", "though", "while", "whereas", "since",
    "similarly", "likewise", "yet", "but", "so", "still", "instead", "meanwhile", "nevertheless", "nonetheless",
    "first", "second", "third", "finally", "lastly", "then", "even so", "that said", "in practice", "to this end",
    "accordingly", "otherwise", "if", "when", "unlike", "despite", "given",
]

ADJ_TRIAD_WORDS = set(
    "efficient scalable robust accurate interpretable flexible reliable effective comprehensive generalizable "
    "practical lightweight secure fast simple novel innovative transparent explainable fair adaptive sustainable "
    "rigorous systematic holistic seamless intuitive modular extensible portable precise consistent stable "
    "safe trustworthy responsible inclusive equitable affordable accessible timely relevant meaningful".split()
)

# Evaluative adjectives and intensifying adverbs (SKILL.md section 13). Median per 100 words:
# human arXiv abstracts 0.5 and 0.4; AI-drafted benchmark samples 3.1 and 1.0.
EVAL_ADJ_RE = re.compile(
    r"\b(?:novel|innovative|comprehensive|robust|efficient|effective|scalable|powerful|promising|significant|substantial|"
    r"crucial|critical|essential|important|valuable|rich|holistic|seamless|transformative|unprecedented|cutting-edge|"
    r"state-of-the-art|rigorous|systematic|reliable|flexible|practical|sophisticated|remarkable|impressive|pressing|"
    r"urgent|devastating|ambitious|meaningful|lasting|intricate|nuanced|unique|fundamental|vital|pivotal|invaluable|"
    r"noteworthy|compelling|interdisciplinary|world-class|groundbreaking|profound|exceptional|outstanding|excellent)\b",
    re.I)
INTENSIFIER_RE = re.compile(
    r"\b(?:significantly|substantially|considerably|remarkably|highly|greatly|effectively|seamlessly|efficiently|"
    r"increasingly|particularly|notably|deeply|truly|fundamentally|inherently|critically|extremely|incredibly|vastly|"
    r"dramatically|markedly|meticulously|comprehensively|strategically|crucially|thoroughly|profoundly|tremendously)\b",
    re.I)
CLAUSE_RE = re.compile(
    r",\s*(?:which|where|while|whereas|thereby|with|leading|resulting|making|enabling|allowing|highlighting|"
    r"underscoring|demonstrating|providing|ensuring|indicating|suggesting|reflecting|revealing|paving)\b|\bwhich\b",
    re.I)

SUMMARY_CLOSER_RE = re.compile(
    r"^(?:these (?:findings|results|observations|insights)|this (?:highlights|underscores|demonstrates|shows|suggests|"
    r"illustrates|emphasi[sz]es|reinforces|points)|overall|taken together|in summary|to summari[sz]e|ultimately|"
    r"collectively|together,? these|in conclusion|in short|by doing so|in doing so|as such)\b",
    re.I,
)

HEDGES = r"\b(?:may|might|could|possibly|perhaps|likely|unlikely|suggests?|suggested|appears?|appeared|seems?|seemed|indicates?|probably|presumably|tends? to|potentially|somewhat|relatively)\b"
BOOSTERS = r"\b(?:clearly|obviously|certainly|indeed|undoubtedly|always|never|must|definitely|strongly|substantially|significantly|demonstrates?|proves?|establish(?:es)?)\b"

# Usage slips common in academic English written by non-native writers. Not AI tells: they are listed
# separately and never count toward the tell index. Every entry is described in references/proofread.md;
# keep the two in sync. Each entry: (label, regex), matched case-insensitively. High precision only.
USAGE = [
    ("discuss about: discuss", r"\bdiscuss(?:es|ed|ing)?\s+about\b"),
    ("emphasize on: emphasize", r"\bemphasi[sz](?:e|es|ed|ing)\s+on\b"),
    ("despite of: despite", r"\bdespite\s+of\b"),
    ("besides of: besides", r"\bbesides\s+of\b"),
    ("consist from/by: consist of", r"\bconsist(?:s|ed|ing)?\s+(?:from|by)\b"),
    ("is consisted of: consists of", r"\b(?:is|are|was|were|be|been|being)\s+consisted\b"),
    ("comprises of: comprises", r"\bcompris(?:e|es|ing)\s+of\b"),
    ("depend of: depend on", r"\bdepend(?:s|ed|ing)?\s+of\b"),
    ("different with: different from", r"\bdifferent\s+with\b(?!\s+respect\b)"),
    ("similar with: similar to", r"\bsimilar\s+with\b(?!\s+respect\b)"),
    ("the same with: the same as", r"\bthe\s+same\s+with\b(?!\s+respect\b)"),
    ("compared than: compared with", r"\bcompared\s+than\b"),
    ("in the same time: at the same time",
     r"\bin\s+the\s+same\s+time\b(?![- ](?:period|frame|window|span|slot|interval|step|scale|range|budget|limit))"),
    ("in the other hand: on the other hand", r"\bin\s+the\s+other\s+hand\b"),
    ("pay attention on: pay attention to", r"\bpa(?:y|ys|id|ying)\s+(?:more\s+|much\s+|little\s+|special\s+|close\s+)?attention\s+(?:on|at)\b"),
    ("can be able to: can", r"\bcan\s+be\s+able\s+to\b"),
    ("capable to: capable of", r"\bcapable\s+to\b"),
    ("worth to: worth + -ing", r"\bworth\s+to\s+[a-z]+"),
    ("more + comparative", r"\bmore\s+(?:better|worse|faster|slower|easier|harder|larger|smaller|higher|lower|bigger|stronger|weaker)\b"),
    ("the most of: most of", r"\bthe\s+most\s+of\s+(?:the|them|these|those|our|their|its)\b"),
    ("existed: existing", r"\bexisted\s+(?:methods?|approaches|techniques|tools|solutions|studies|systems|models|works?|frameworks?|datasets?)\b"),
    ("uncountable noun made plural", r"\b(?:informations|feedbacks|softwares|equipments|knowledges|researches|advices|evidences)\b"),
    ("allow/enable to + verb: add an object or use -ing", r"\b(?:allow|allows|enable|enables|permit|permits)\s+to\s+[a-z]+"),
    ("suggest/recommend to + verb: use -ing",
     r"\b(?:suggest|suggests|suggested|recommend|recommends|recommended)\s+to\s+(?:use|apply|adopt|add|remove|replace|perform|conduct|run|train|test|evaluate|implement|consider|investigate|study|explore|design|build|combine|choose|select|introduce|improve|reduce|increase)\b"),
    ("lacks of: lacks", r"\black(?:s|ed|ing)\s+of\b"),
    ("although ..., but: drop one", r"\b(?:although|though)\s+[^.;:,]*?\s[^.;:,]{2,120}?,\s*but\b"),
    ("because ..., so: drop one", r"\bbecause\s+[^.;:,]*?\s[^.;:,]{2,120}?,\s*so\b(?!-)"),
    ("the reason is because: the reason is that", r"\breason\s+(?:is|was)\s+because\b"),
    ("according to me/us: in my/our view", r"\baccording\s+to\s+(?:me|us)\b"),
    ("as following: as follows", r"\bas\s+following\s*:"),
    ("comma before a reported clause",
     r"\b(?:explain|explains|explained|show|shows|showed|understand|determine|determines|investigate|investigates|ask|asks)\s*,\s+(?:why|how|whether|that)\b"),
]
COMPILED_USAGE = [(lab, re.compile(rx, re.I)) for lab, rx in USAGE]

ABBREVIATIONS = [
    "e.g.", "i.e.", "et al.", "etc.", "vs.", "cf.", "Fig.", "Figs.", "Eq.", "Eqs.", "Sec.", "Secs.", "Tab.", "No.",
    "Ref.", "Refs.", "Dr.", "Prof.", "Mr.", "Ms.", "approx.", "resp.", "Ch.", "Vol.", "pp.", "ca.", "Inc.", "Ltd.",
    "U.S.", "U.K.", "Jan.", "Feb.", "Mar.", "Apr.", "Jun.", "Jul.", "Aug.", "Sep.", "Sept.", "Oct.", "Nov.", "Dec.",
    "St.", "Thm.", "Def.", "Prop.", "Lem.", "Alg.", "Corr.", "Suppl.",
]

# ---------------------------------------------------------------------------
# Text preparation
# ---------------------------------------------------------------------------

CITE_CMD = re.compile(r"\\(?:cite|citep|citet|citealp|citealt|citeauthor|citeyear|autocite|parencite|textcite|footcite|nocite)\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}")
REF_CMD = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref|pageref|vref|nameref)\*?\{([^}]*)\}")
LABEL_CMD = re.compile(r"\\label\{([^}]*)\}")


def strip_latex(text):
    """Return prose from LaTeX source, for analysis only (not for output)."""
    m = re.search(r"\\begin\{document\}", text)
    if m:
        text = text[m.end():]
    text = re.sub(r"\\end\{document\}.*", "", text, flags=re.S)
    text = re.sub(r"(?<!\\)%.*", "", text)  # comments
    for env in ("equation", "align", "gather", "multline", "eqnarray", "displaymath", "math", "lstlisting", "verbatim",
                "minted", "algorithm", "algorithmic", "tikzpicture", "tabular", "tabularx", "thebibliography"):
        text = re.sub(r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (env, env), " ", text, flags=re.S)
    text = re.sub(r"\\\[.*?\\\]", " ", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"(?<!\\)\$[^$]*?(?<!\\)\$", " MATH ", text, flags=re.S)
    text = re.sub(r"\\\(.*?\\\)", " MATH ", text, flags=re.S)
    text = CITE_CMD.sub(" [CIT]", text)
    text = REF_CMD.sub(" REF", text)
    text = LABEL_CMD.sub(" ", text)
    text = re.sub(r"\\(?:sub)*section\*?\{([^}]*)\}", r"\n\n# \1\n\n", text)
    text = re.sub(r"\\(?:chapter|paragraph|subparagraph)\*?\{([^}]*)\}", r"\n\n# \1\n\n", text)
    text = re.sub(r"\\(?:caption|footnote)\{", " (", text)
    text = re.sub(r"\\(?:emph|textbf|textit|texttt|textsc|textrm|textsf|underline|mbox|text)\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\item\b", "\n\n", text)
    text = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?", "\n\n", text)
    text = text.replace("---", "\u2014").replace("--", "\u2013")
    text = re.sub(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?", " ", text)  # remaining commands
    text = text.replace("~", " ").replace("\\\\", " ").replace("{", "").replace("}", "")
    text = re.sub(r"\\([%&_#$])", r"\1", text)
    return text


def strip_markdown(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " CODE ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"^\s{0,3}>\s?", "", text, flags=re.M)
    text = re.sub(r"<[^>]+>", " ", text)
    return text


def prepare(raw, fmt):
    if fmt == "tex":
        return strip_latex(raw)
    if fmt == "md":
        return strip_markdown(raw)
    return raw


def split_paragraphs(text):
    paras = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block:
            continue
        is_heading = block.startswith("#") or (len(block.split()) <= 8 and not re.search(r"[.!?:]$", block))
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        paras.append({"text": " ".join(lines), "heading": is_heading, "raw": block})
    return paras


_ABBR_TOKENS = {a: a.replace(".", "\u2024") for a in ABBREVIATIONS}


def split_sentences(paragraph):
    text = paragraph
    for a, protected in _ABBR_TOKENS.items():
        text = re.sub(r"(?<![A-Za-z])" + re.escape(a), protected, text)
    text = re.sub(r"(?<=\d)\.(?=\d)", "\u2024", text)  # decimals
    text = re.sub(r"\b([A-Z])\.(?=\s?[A-Z]\.)", "\\1\u2024", text)  # initials like J. K.
    parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9\\\u201c])", text)
    out = []
    for p in parts:
        p = p.replace("\u2024", ".").strip()
        if p:
            out.append(p)
    return out


WORD_RE = re.compile(r"[A-Za-z\u00C0-\u024F]+(?:[-'][A-Za-z\u00C0-\u024F]+)*|\d+(?:[.,]\d+)*%?")


def words(text):
    return WORD_RE.findall(text)


# ---------------------------------------------------------------------------
# Scanning
# ---------------------------------------------------------------------------

WEIGHTS = {
    # Weights for the tell index. Phrase weights live in PHRASES; these cover the other checks.
    "tier1": 2.5, "tier2": 0.5, "chatbot": 6.0, "tail": 1.0, "zombie": 0.5, "dash": 1.0, "additive_opener": 0.75,
    "summary_closer": 2.5, "triad": 1.5, "citation_dump": 0.5, "bold_label": 2.0, "repeated_opener": 1.0,
    "stacked_modifiers": 1.5, "stacked_clauses": 1.5, "monotone_run": 1.0,
}

# A conventional frame whose slots hold a citation or a number is "filled": phrasebanks teach these frames,
# and people use them honestly. Filled frames count at 30% weight. See references/moves.md.
FILLED_RE = re.compile(r"\[CIT\]|\[\d|\([^()]*\b(?:19|20)\d\d[a-z]?\)|\bet al\b|\d")
FILLABLE = {"frame", "significance", "attrib", "limit", "closer"}

COMPILED_T1 = [(lab, re.compile(rx, re.I)) for lab, rx in TIER1]
COMPILED_T2 = [(lab, re.compile(rx, re.I)) for lab, rx in TIER2]
COMPILED_PH = [(cat, lab, re.compile(rx, re.I | re.M), w) for cat, lab, rx, w in PHRASES]


def first_words(sentence, n=3):
    w = re.findall(r"[A-Za-z']+", sentence.lower())
    return " ".join(w[:n])


def opener_type(sentence):
    s = sentence.lower().lstrip("\"'([ ")
    for o in ADDITIVE_OPENERS:
        if s.startswith(o + ",") or s.startswith(o + " "):
            return "additive", o
    for o in RELATION_OPENERS:
        if s.startswith(o + ",") or s.startswith(o + " "):
            return "relation", o
    return None, None


CLAUSES_FRONTED_RE = re.compile(
    r"^(?:while|whereas|although|though|because|since|when|whenever|if|unless|until|before|after|once|despite|"
    r"to\s+(?:evaluate|assess|test|measure|validate|verify|quantify|estimate|determine|address|bridge|overcome|"
    r"solve|tackle|improve|investigate|examine|study|explore|understand|analyze|analyse|achieve|handle|capture|"
    r"mitigate|reduce|prevent|enable|support|train|build|compute|demonstrate|compare|identify|detect|predict))\b[^.;]{3,110},",
    re.I,
)
PASSIVE_APPROX_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:not\s+)?(?:\w+ly\s+)?[a-z]{3,}(?:ed|en|built|made|set|run|put|cut|found|held|kept|left|sent|spent|split|taught|thought|told|understood|worn|won)\b",
    re.I,
)
ARTICLES_SET = {"a", "an", "the"}
S_MAX_WORDS = 19
L_MIN_WORDS = 28


def length_class(wc):
    if wc <= S_MAX_WORDS:
        return "S"
    if wc >= L_MIN_WORDS:
        return "L"
    return "M"


def scan_text(text, fmt, raw=None):
    paras = split_paragraphs(text)
    hits = []
    usage = []
    sentence_lengths = []
    para_stats = []
    openers = Counter()
    n_sent = 0
    n_additive = 0
    n_relation = 0
    n_eval_adj = 0
    n_intens = 0
    n_fronted = 0
    n_trailing_ing = 0
    n_passive = 0
    n_articles = 0
    total_words = 0
    rhythm_paras = []
    total_flat3 = 0
    for pi, para in enumerate(paras, 1):
        if para["heading"]:
            continue
        sents = split_sentences(para["text"])
        p_words = 0
        p_hits = 0
        prev_first = []
        p_lengths = []
        for si, s in enumerate(sents, 1):
            wlist = words(s)
            wc = len(wlist)
            if wc == 0:
                continue
            if si == 1 and wc <= 3 and len(sents) > 1 and re.match(r"^[A-Z][\w\s-]*[.:]$", s):
                continue  # run-in label such as "Limitations." or "Aim 1:"
            p_words += wc
            p_lengths.append(wc)
            sentence_lengths.append(wc)
            n_sent += 1
            n_articles += sum(1 for w in wlist if w.lower() in ARTICLES_SET)
            if CLAUSES_FRONTED_RE.match(s.lstrip("\"'( ")):
                n_fronted += 1
            if PASSIVE_APPROX_RE.search(s):
                n_passive += 1
            loc = "p%d.s%d" % (pi, si)

            def add(cat, label, snippet, weight=None):
                hits.append({"loc": loc, "cat": cat, "label": label, "text": snippet,
                             "w": WEIGHTS.get(cat, 1.0) if weight is None else weight})

            for lab, rx in COMPILED_USAGE:
                for m in rx.finditer(s):
                    usage.append({"loc": loc, "label": lab, "text": m.group(0)[:60]})
            for lab, rx in COMPILED_T1:
                for m in rx.finditer(s):
                    add("tier1", lab, m.group(0))
            for lab, rx in COMPILED_T2:
                for m in rx.finditer(s):
                    add("tier2", lab, m.group(0))
            filled = bool(FILLED_RE.search(s))
            for cat, lab, rx, w in COMPILED_PH:
                for m in rx.finditer(s):
                    if filled and cat in FILLABLE:
                        add(cat, lab + " (filled)", m.group(0).strip(), w * 0.3)
                    else:
                        add(cat, lab, m.group(0).strip(), w)
            for m in TAIL_RE.finditer(s):
                n_trailing_ing += 1
                add("tail", "participial tail", s[m.start():m.start() + 40].strip() + " ...")
            for m in ZOMBIE_RE.finditer(s):
                add("zombie", "nominalization", m.group(0))
            n_dash = s.count("\u2014") + len(re.findall(r"\s\u2013\s", s)) + len(re.findall(r"\s--\s", s))
            for _ in range(n_dash):
                add("dash", "dash", "\u2014")
            otype, oword = opener_type(s)
            if otype == "additive":
                n_additive += 1
                add("additive_opener", "additive opener", oword)
            elif otype == "relation":
                n_relation += 1
            if otype:
                openers[oword] += 1
            for m in re.finditer(r"\b(\w+), (\w+),? and (\w+)\b", s):
                trio = [g.lower() for g in m.groups()]
                if sum(1 for t in trio if t in ADJ_TRIAD_WORDS) >= 2:
                    add("triad", "adjective triad", m.group(0))
            adjs = EVAL_ADJ_RE.findall(s)
            ints = INTENSIFIER_RE.findall(s)
            n_eval_adj += len(adjs)
            n_intens += len(ints)
            if len(adjs) + len(ints) >= 3:
                add("stacked_modifiers", "%d evaluative modifiers" % (len(adjs) + len(ints)), ", ".join((adjs + ints)[:5]))
            n_clauses = len(CLAUSE_RE.findall(s))
            if n_clauses >= 3 or (n_clauses >= 2 and wc >= 35):
                add("stacked_clauses", "%d stacked clauses, %d words" % (n_clauses, wc), s[:60] + " ...")
            for m in re.finditer(r"\[CIT\]|\[(\d+(?:\s*[-\u2013,]\s*\d+){3,})\]", s):
                if m.group(1):
                    add("citation_dump", "citation list (4+)", m.group(0))
            fw = first_words(s, 1)
            if fw and len(prev_first) >= 2 and prev_first[-1] == fw and prev_first[-2] == fw:
                add("repeated_opener", "3 sentences open with '%s'" % fw, fw)
            prev_first.append(fw)
        run = 1
        for i in range(1, len(p_lengths)):
            run = run + 1 if abs(p_lengths[i] - p_lengths[i - 1]) <= 4 else 1
            if run == 5:
                hits.append({"loc": "p%d" % pi, "cat": "monotone_run", "label": "5+ similar-length sentences",
                             "text": ", ".join(str(x) for x in p_lengths), "w": WEIGHTS["monotone_run"]})
        if sents:
            last = sents[-1]
            if SUMMARY_CLOSER_RE.match(last.lstrip("\"'( ")) and len(sents) > 1:
                hits.append({"loc": "p%d.s%d" % (pi, len(sents)), "cat": "summary_closer", "label": "summary closer",
                             "text": last[:70] + ("..." if len(last) > 70 else ""), "w": WEIGHTS["summary_closer"]})
        total_words += p_words
        p_seq = "-".join(length_class(x) for x in p_lengths)
        p_flat3 = sum(1 for i in range(len(p_lengths) - 2) if max(p_lengths[i:i + 3]) - min(p_lengths[i:i + 3]) <= 5)
        total_flat3 += p_flat3
        rhythm_paras.append({"para": pi, "sequence": p_seq, "lengths": p_lengths, "flat_runs": p_flat3})
        para_stats.append({"para": pi, "words": p_words, "sentences": len(p_lengths),
                           "mean_len": round(statistics.mean(p_lengths), 1) if p_lengths else 0,
                           "rhythm": p_seq, "flat_runs": p_flat3})
    if raw is not None:
        for m in re.finditer(r"\*\*[^*\n]{1,60}:\*\*|\*\*[^*\n]{1,60}\*\*:|\\textbf\{[^}]{1,60}:\}", raw):
            hits.append({"loc": "-", "cat": "bold_label", "label": "bold label", "text": m.group(0), "w": WEIGHTS["bold_label"]})
        if fmt == "tex":
            for m in CITE_CMD.finditer(raw):
                keys = [k for k in m.group(1).split(",") if k.strip()]
                if len(keys) >= 4:
                    hits.append({"loc": "-", "cat": "citation_dump", "label": "citation list (4+)", "text": m.group(0)[:60], "w": WEIGHTS["citation_dump"]})

    stats = sentence_stats(sentence_lengths)
    stats.update({
        "words": total_words,
        "paragraphs": len(para_stats),
        "additive_opener_rate": round(n_additive / n_sent, 3) if n_sent else 0,
        "relation_opener_rate": round(n_relation / n_sent, 3) if n_sent else 0,
        "paragraph_words_sd": round(statistics.pstdev([p["words"] for p in para_stats]), 1) if len(para_stats) > 1 else 0,
        "eval_adjectives_per_100w": round(n_eval_adj / total_words * 100, 2) if total_words else 0,
        "intensifiers_per_100w": round(n_intens / total_words * 100, 2) if total_words else 0,
    })
    n_s_cls = sum(1 for x in sentence_lengths if x <= S_MAX_WORDS)
    n_l_cls = sum(1 for x in sentence_lengths if x >= L_MIN_WORDS)
    n_m_cls = len(sentence_lengths) - n_s_cls - n_l_cls
    rhythm = {
        "cut_points": {"S_max": S_MAX_WORDS, "L_min": L_MIN_WORDS},
        "paragraphs": rhythm_paras,
        "flat_runs_total": total_flat3,
        "share_S": round(n_s_cls / n_sent, 3) if n_sent else 0,
        "share_M": round(n_m_cls / n_sent, 3) if n_sent else 0,
        "share_L": round(n_l_cls / n_sent, 3) if n_sent else 0,
    }
    clauses = {
        "fronted_sub_rate": round(n_fronted / n_sent, 3) if n_sent else 0,
        "trailing_ing_per_100s": round(n_trailing_ing / n_sent * 100, 1) if n_sent else 0,
        "passive_per_100s": round(n_passive / n_sent * 100, 1) if n_sent else 0,
        "articles_per_1k": round(n_articles / total_words * 1000, 1) if total_words else 0,
    }
    index = tell_index(hits, total_words)
    return {"stats": stats, "rhythm": rhythm, "clauses": clauses, "paragraphs": para_stats, "hits": hits,
            "usage": usage, "tell_index": index, "openers": openers.most_common(8)}


def sentence_stats(lengths):
    if not lengths:
        return {"sentences": 0}
    mean = statistics.mean(lengths)
    sd = statistics.pstdev(lengths) if len(lengths) > 1 else 0.0
    return {
        "sentences": len(lengths),
        "mean_sentence": round(mean, 1),
        "sd_sentence": round(sd, 1),
        "cv_sentence": round(sd / mean, 2) if mean else 0,
        "share_le10": round(sum(1 for x in lengths if x <= 10) / len(lengths), 3),
        "share_ge35": round(sum(1 for x in lengths if x >= 35) / len(lengths), 3),
        "max_sentence": max(lengths),
    }


def tell_index(hits, total_words):
    if total_words == 0:
        return 0
    score = 0.0
    tier2_count = Counter()
    for h in hits:
        if h["cat"] == "tier2":
            tier2_count[h["loc"].split(".")[0]] += 1
            continue
        score += h.get("w", 1.0)
    # tier-2 words count only beyond two per paragraph
    score += sum(max(0, c - 2) for c in tier2_count.values()) * WEIGHTS["tier2"]
    density = score / total_words * 1000.0
    return int(round(100 * (1 - math.exp(-density / 45.0))))


def band(index):
    if index < 20:
        return "low"
    if index < 45:
        return "moderate"
    return "high"


# ---------------------------------------------------------------------------
# Fidelity (revised vs original)
# ---------------------------------------------------------------------------

def citation_tokens(raw, fmt):
    toks = Counter()
    if fmt == "tex":
        for m in CITE_CMD.finditer(raw):
            for k in m.group(1).split(","):
                if k.strip():
                    toks["\\cite{%s}" % k.strip()] += 1
    for m in re.finditer(r"\[(\d+(?:\s*[-\u2013,]\s*\d+)*)\]", raw):
        for part in re.split(r"\s*,\s*", m.group(1)):
            rng = re.split(r"\s*[-\u2013]\s*", part)
            if len(rng) == 2 and rng[0].isdigit() and rng[1].isdigit() and int(rng[1]) - int(rng[0]) < 60:
                for n in range(int(rng[0]), int(rng[1]) + 1):
                    toks["[%d]" % n] += 1
            elif part.strip().isdigit():
                toks["[%s]" % part.strip()] += 1
    months = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
              "November", "December", "Jan", "Feb", "Mar", "Apr", "Jun", "Jul", "Aug", "Sep", "Sept", "Oct", "Nov", "Dec"}
    name = r"[A-Z][A-Za-z\u00C0-\u024F'-]+(?: et al\.?| and [A-Z][A-Za-z'-]+| & [A-Z][A-Za-z'-]+)?"
    # "(Smith et al., 2020; Lee, 2019)" and "Smith et al. (2020)"
    for grp in re.finditer(r"\(([^()]*?(?:19|20)\d\d[a-z]?[^()]*)\)", raw):
        for m in re.finditer(r"(%s),? ((?:19|20)\d\d[a-z]?)" % name, grp.group(1)):
            if m.group(1).split()[0] not in months:
                toks["%s %s" % (m.group(1).split()[0], m.group(2))] += 1
    for m in re.finditer(r"(%s) \(((?:19|20)\d\d[a-z]?)\)" % name, raw):
        if m.group(1).split()[0] not in months:
            toks["%s %s" % (m.group(1).split()[0], m.group(2))] += 1
    return toks


def number_tokens(text):
    t = re.sub(r"\[(\d+(?:\s*[-\u2013,]\s*\d+)*)\]", " ", text)  # numeric citations
    t = re.sub(r"\\(?:cite|ref|label|eqref|cref|autoref)\w*\{[^}]*\}", " ", t)
    nums = re.findall(r"(?<![\w.])\d+(?:[.,]\d+)*(?:\s?%)?", t)
    return Counter(n.replace(" ", "") for n in nums)


def ref_tokens(raw):
    toks = Counter()
    for m in REF_CMD.finditer(raw):
        toks["ref:" + m.group(1)] += 1
    for m in LABEL_CMD.finditer(raw):
        toks["label:" + m.group(1)] += 1
    for m in re.finditer(r"\b(Fig(?:ure)?s?\.?|Tables?|Tab\.|Sec(?:tion)?s?\.?|Eq(?:uation)?s?\.?|Appendix|Algorithm|Theorem|Lemma|Hypothesis|Aim)\s*~?\(?([A-Z]?\d+(?:\.\d+)*[a-z]?)\)?", raw):
        kind = m.group(1).lower().rstrip(".s")
        kind = {"figure": "fig", "tab": "table", "section": "sec", "equation": "eq"}.get(kind, kind)
        toks["%s %s" % (kind, m.group(2))] += 1
    return toks


_NAME_TOKEN = re.compile(r"[A-Za-z\u00C0-\u024F][\w\u00C0-\u024F'\u2019-]*")
_PLACEHOLDER_WORDS = {"MATH", "REF", "CODE", "CIT", "I"}


def vocabulary(text):
    return {w.lower() for w in re.findall(r"[A-Za-z\u00C0-\u024F][\w\u00C0-\u024F]*", text or "")}


def name_tokens(text):
    """Words that look like names, in order of first use: capitalized words that do not open a sentence,
    and words with inner capitals or digits anywhere (GitHub, ICSE, GPT4o)."""
    t = re.sub(r"\[\[[^\]]*\]\]|\[CIT\]|\[[\d,\s\u2013-]+\]", " ", text)
    t = re.sub(r"(?m)^\s*(?:#+|[-*+]|\d+[.)])\s+", "\n", t)  # headings, bullets, numbered items
    seen, out = set(), []
    for m in _NAME_TOKEN.finditer(t):
        prev = t[:m.start()]
        stripped = prev.rstrip()
        opens = not stripped or stripped[-1] in ".?!:;\"\u201c\u201d(*" or "\n" in prev[len(stripped):]
        tok = re.sub(r"['\u2019]s$", "", m.group(0)).strip("-'\u2019")
        for i, part in enumerate(tok.split("-")):
            if not part or not part[0].isalpha() or part in _PLACEHOLDER_WORDS:
                continue
            inner = any(c.isupper() for c in part[1:]) or any(c.isdigit() for c in part)
            if not (part[0].isupper() or inner) or (i == 0 and opens and not inner):
                continue
            if part.lower() not in seen:
                seen.add(part.lower())
                out.append(part)
    return out


def ngrams(text, n=4):
    t = re.sub(r"\[CIT\]|\[\d[^\]]*\]|\\cite\w*\{[^}]*\}", " ", text)
    toks = [w.lower() for w in re.findall(r"[A-Za-z']+", t)]
    return [tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)]


def _edit_distance(a, b):
    """Word-level Levenshtein distance: each replaced, inserted, or deleted word costs one."""
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


def changed_words(orig_text, rev_text):
    """Words changed from the original to the revision: the word-level edit distance (a replaced, inserted, or
    deleted word counts once). Unchanged sentences are matched first, so only the changed stretches are compared
    word by word; a very long changed stretch falls back to an approximate alignment. Case and punctuation are
    ignored. Returns (changed, words in the original)."""
    def sents(text):
        return [tuple(w.lower() for w in words(s)) for p in split_paragraphs(text) for s in split_sentences(p["text"])]
    a, b = sents(orig_text), sents(rev_text)
    changed = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        wa = [w for s in a[i1:i2] for w in s]
        wb = [w for s in b[j1:j2] for w in s]
        if len(wa) * len(wb) <= 4_000_000:
            changed += _edit_distance(wa, wb)
        else:
            changed += sum(max(x2 - x1, y2 - y1) for t, x1, x2, y1, y2 in
                           difflib.SequenceMatcher(None, wa, wb, autojunk=False).get_opcodes() if t != "equal")
    return changed, sum(len(s) for s in a)


def fidelity(orig_raw, orig_fmt, rev_raw, rev_fmt, notes_raw=None):
    o_text, r_text = prepare(orig_raw, orig_fmt), prepare(rev_raw, rev_fmt)
    o_num, r_num = number_tokens(o_text), number_tokens(r_text)
    n_num = number_tokens(notes_raw) if notes_raw else Counter()
    o_cit, r_cit = citation_tokens(orig_raw, orig_fmt), citation_tokens(rev_raw, rev_fmt)
    o_ref, r_ref = ref_tokens(orig_raw), ref_tokens(rev_raw)
    o_grams = set(ngrams(o_text))
    r_grams = ngrams(r_text)
    shared = sum(1 for g in r_grams if g in o_grams) / len(r_grams) if r_grams else 0.0
    o_words, r_words = len(words(o_text)), len(words(r_text))
    o_vocab = vocabulary(o_text)
    n_vocab = vocabulary(prepare(notes_raw, "md")) if notes_raw else set()
    new_names = [n for n in name_tokens(r_text) if n.lower() not in o_vocab]
    n_changed, n_orig = changed_words(o_text, r_text)
    return {
        "changed_words": {"count": n_changed, "of": n_orig, "share": round(n_changed / n_orig, 3) if n_orig else 0},
        "names": {"added": new_names,
                  "unsourced": [n for n in new_names if n.lower() not in n_vocab] if notes_raw is not None else None},
        "numbers": {"original": sum(o_num.values()), "kept": sum((o_num & r_num).values()),
                    "missing": sorted((o_num - r_num).elements()), "added": sorted((r_num - o_num).elements()),
                    "unsourced": sorted(n for n in set(r_num) - set(o_num) - set(n_num)) if notes_raw is not None else None},
        "citations": {"original": len(o_cit), "kept": len(set(o_cit) & set(r_cit)),
                      "missing": sorted(set(o_cit) - set(r_cit)), "added": sorted(set(r_cit) - set(o_cit))},
        "references": {"original": len(o_ref), "kept": len(set(o_ref) & set(r_ref)),
                       "missing": sorted(set(o_ref) - set(r_ref)), "added": sorted(set(r_ref) - set(o_ref))},
        "shared_4grams": round(shared, 3),
        "length_ratio": round(r_words / o_words, 3) if o_words else 0,
        "placeholders": re.findall(r"\[\[ADD:[^\]]*\]\]", rev_raw),
    }


# ---------------------------------------------------------------------------
# Voice profile
# ---------------------------------------------------------------------------

def profile(text):
    paras = [p for p in split_paragraphs(text) if not p["heading"]]
    sents = [s for p in paras for s in split_sentences(p["text"])]
    lengths = [len(words(s)) for s in sents if words(s)]
    allw = [w.lower() for w in words(" ".join(p["text"] for p in paras))]
    n = len(allw) or 1
    per_k = lambda c: round(c / n * 1000, 1)
    body = " ".join(p["text"] for p in paras)
    openers = Counter()
    n_conn = 0
    for s in sents:
        t, o = opener_type(s)
        if t:
            n_conn += 1
            openers[o] += 1
    first = Counter(first_words(s, 1) for s in sents if first_words(s, 1))
    res = sentence_stats(lengths)
    res.update({
        "words": len(allw),
        "paragraphs": len(paras),
        "mean_paragraph_words": round(statistics.mean([len(words(p["text"])) for p in paras]), 1) if paras else 0,
        "connective_opener_rate": round(n_conn / len(sents), 3) if sents else 0,
        "top_connective_openers": openers.most_common(10),
        "top_sentence_first_words": first.most_common(10),
        "we_per_1k": per_k(sum(1 for w in allw if w in ("we", "our", "us", "ours"))),
        "i_per_1k": per_k(sum(1 for w in allw if w in ("i", "my", "me", "mine"))),
        "passive_per_100_sentences": round(len(re.findall(r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?\w+(?:ed|en)\b", body, re.I)) / (len(sents) or 1) * 100, 1),
        "hedges_per_1k": per_k(len(re.findall(HEDGES, body, re.I))),
        "boosters_per_1k": per_k(len(re.findall(BOOSTERS, body, re.I))),
        "semicolons_per_1k": per_k(body.count(";")),
        "colons_per_1k": per_k(body.count(":")),
        "parentheses_per_1k": per_k(body.count("(")),
        "dashes_per_1k": per_k(body.count("\u2014") + len(re.findall(r"\s\u2013\s|\s--\s", body))),
        "citation_style": "numeric" if re.search(r"\[\d", body) or "[CIT]" in body else (
            "author-year" if re.search(r"\((?:[A-Z][a-z]+[^()]*)(?:19|20)\d\d\)", body) else "unknown"),
    })
    return res


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def detect_format(path, forced):
    if forced:
        return forced
    p = (path or "").lower()
    if p.endswith(".tex"):
        return "tex"
    if p.endswith((".md", ".markdown")):
        return "md"
    return "txt"


def read(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def print_report(name, res, fid=None):
    st = res["stats"]
    print("== %s" % name)
    print("tell index: %d/100 (%s)   words %d   paragraphs %d   sentences %d" % (
        res["tell_index"], band(res["tell_index"]), st.get("words", 0), st.get("paragraphs", 0), st.get("sentences", 0)))
    if st.get("sentences"):
        print("sentences: mean %.1f words, sd %.1f, <=10 words %d%%, >=35 words %d%%, longest %d" % (
            st["mean_sentence"], st["sd_sentence"], round(st["share_le10"] * 100), round(st["share_ge35"] * 100), st["max_sentence"]))
        print("openers: additive %d%%, relation %d%% of sentences   paragraph length sd %.1f words" % (
            round(st["additive_opener_rate"] * 100), round(st["relation_opener_rate"] * 100), st["paragraph_words_sd"]))
        print("modifiers per 100 words: evaluative adjectives %.1f, intensifiers %.1f (human abstracts: about 0.5 and 0.4)" % (
            st["eval_adjectives_per_100w"], st["intensifiers_per_100w"]))
        rhy = res.get("rhythm", {})
        if rhy.get("paragraphs"):
            p_desc = ", ".join("p%d %s%s" % (p["para"], p["sequence"], " [flat %d]" % p["flat_runs"] if p["flat_runs"] else "")
                               for p in rhy["paragraphs"][:8])
            if len(rhy["paragraphs"]) > 8:
                p_desc += ", ... (%d more)" % (len(rhy["paragraphs"]) - 8)
            print("rhythm (S<=19, M=20-27, L>=28): %s   flat 3-runs %d   S/M/L %d%%/%d%%/%d%%" % (
                p_desc, rhy["flat_runs_total"], round(rhy["share_S"] * 100), round(rhy["share_M"] * 100), round(rhy["share_L"] * 100)))
        cl = res.get("clauses", {})
        if cl:
            print("clauses & syntax (not in tell index): fronted sub %d%% (human ~10%%), trailing -ing %.1f/100s (human ~5), passive %.0f/100s (human 22-31), articles %.0f/1k (human 72-85)" % (
                round(cl["fronted_sub_rate"] * 100), cl["trailing_ing_per_100s"], cl["passive_per_100s"], cl["articles_per_1k"]))
    if res.get("usage"):
        print("usage slips to check by hand (not AI tells; not counted in the tell index):")
        for u in res["usage"][:15]:
            print("  %-8s %-46s %s" % (u["loc"], u["label"][:46], u["text"]))
        if len(res["usage"]) > 15:
            print("  ... %d more" % (len(res["usage"]) - 15))
    by_cat = Counter(h["cat"] for h in res["hits"])
    if by_cat:
        print("counts: " + ", ".join("%s %d" % (c, n) for c, n in by_cat.most_common()))
    order = ["chatbot", "frame", "significance", "closer", "summary_closer", "contrib", "hype", "contrast", "reveal",
             "proposal", "fellowship", "rebuttal", "limit", "attrib", "tier1", "tail", "signpost", "hedge", "verb",
             "zombie", "stacked_modifiers", "stacked_clauses", "monotone_run", "triad", "additive_opener", "dash", "bold_label",
             "citation_dump", "repeated_opener", "tier2"]
    shown = 0
    for cat in order:
        items = [h for h in res["hits"] if h["cat"] == cat]
        if not items:
            continue
        if cat == "tier2":
            words_seen = Counter(h["label"] for h in items)
            print("  [tier2, read in context] " + ", ".join("%s x%d" % (w, c) for w, c in words_seen.most_common()))
            continue
        for h in items[:12]:
            print("  %-8s %-16s %-34s %s" % (h["loc"], cat, h["label"][:34], h["text"][:60]))
            shown += 1
        if len(items) > 12:
            print("  ... %d more %s" % (len(items) - 12, cat))
    if fid:
        print("fidelity vs original:")
        for key in ("numbers", "citations", "references"):
            f = fid[key]
            line = "  %-10s kept %d/%d" % (key, f["kept"], f["original"])
            if f["missing"]:
                line += "   MISSING: " + ", ".join(map(str, f["missing"][:12]))
            if f["added"]:
                line += "   ADDED: " + ", ".join(map(str, f["added"][:12]))
            print(line)
        if fid["numbers"].get("unsourced") is not None:
            if fid["numbers"]["unsourced"]:
                print("  UNSOURCED numbers (in neither the original nor the notes): " + ", ".join(fid["numbers"]["unsourced"]))
            else:
                print("  every added number comes from the original or the notes")
        names = fid["names"]
        if names["unsourced"] is not None:
            if names["unsourced"]:
                print("  NEW NAMES (in neither the original nor the notes): " + ", ".join(names["unsourced"][:20]))
            elif names["added"]:
                print("  every new name comes from the original or the notes")
        elif names["added"]:
            print("  NEW NAMES (not in the original; each must be a fact the author gave you): "
                  + ", ".join(names["added"][:20]))
        cw = fid["changed_words"]
        print("  words changed %d of %d (%.0f%%; a proofread usually changes under 10%%)" % (cw["count"], cw["of"], cw["share"] * 100))
        print("  shared 4-grams %.2f (after a rebuild, above about 0.30 means it still carries the original's wording;"
              " a proofread keeps most)" % fid["shared_4grams"])
        print("  length ratio %.2f" % fid["length_ratio"])
        if fid["placeholders"]:
            print("  placeholders: %d [[ADD]]" % len(fid["placeholders"]))
    print()


def print_profile(name, prof):
    print("== voice profile: %s" % name)
    for k in ("words", "paragraphs", "mean_paragraph_words", "sentences", "mean_sentence", "sd_sentence", "share_le10",
              "share_ge35", "connective_opener_rate", "we_per_1k", "i_per_1k", "passive_per_100_sentences",
              "hedges_per_1k", "boosters_per_1k", "semicolons_per_1k", "colons_per_1k", "parentheses_per_1k",
              "dashes_per_1k", "citation_style"):
        if k in prof:
            print("  %-28s %s" % (k, prof[k]))
    print("  %-28s %s" % ("top_connective_openers", ", ".join("%s (%d)" % kv for kv in prof["top_connective_openers"])))
    print("  %-28s %s" % ("top_sentence_first_words", ", ".join("%s (%d)" % kv for kv in prof["top_sentence_first_words"])))
    print()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scan academic prose for AI-writing tells.")
    ap.add_argument("files", nargs="*", help="files to scan (.tex, .md, .txt), or - for standard input")
    ap.add_argument("--original", help="original draft, for fidelity and overlap checks")
    ap.add_argument("--notes", help="the author's notes or interview answers; numbers found there count as sourced")
    ap.add_argument("--profile", nargs="+", metavar="FILE", help="print voice statistics for these files")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--fail-above", type=int, metavar="N", help="exit 1 if any tell index is above N")
    ap.add_argument("--format", choices=["tex", "md", "txt"], help="force the input format")
    args = ap.parse_args(argv)

    if args.profile:
        out = {}
        texts = []
        for f in args.profile:
            fmt = detect_format(f, args.format)
            texts.append(prepare(read(f), fmt))
            out[f] = profile(texts[-1])
        if len(texts) > 1:
            out["combined (%d files)" % len(texts)] = profile("\n\n".join(texts))
        if args.json:
            print(json.dumps(out, indent=1))
        else:
            for f, prof in out.items():
                print_profile(f, prof)
        return 0

    if not args.files:
        ap.print_help()
        return 2

    results = {}
    worst = 0
    for f in args.files:
        raw = read(f)
        fmt = detect_format(f, args.format)
        res = scan_text(prepare(raw, fmt), fmt, raw=raw)
        fid = None
        if args.original:
            o_raw = read(args.original)
            notes_raw = read(args.notes) if args.notes else None
            fid = fidelity(o_raw, detect_format(args.original, args.format), raw, fmt, notes_raw)
            res["fidelity"] = fid
        results[f] = res
        worst = max(worst, res["tell_index"])
        if not args.json:
            print_report(f, res, fid)
    if args.json:
        print(json.dumps(results, indent=1, default=list))
    if args.fail_above is not None and worst > args.fail_above:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
