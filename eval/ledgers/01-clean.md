SECTION: abstract of an empirical software engineering paper that also presents a detection tool (top-tier software engineering conference); American spelling
MODE: clean
LENGTH: about 127 words, never more than 133 words
FROZEN: AI coding assistants; GitHub Copilot; ChatGPT; 1,247; over 3.2 million; self-admitted technical debt (SATD); AI-assisted commits; human-authored commits; 1.8 times; design debt; test debt; DebtLens; static analysis; large language model (LLM), spelled out at its first use; AI-induced technical debt; F1-score; 0.87

LEDGER:
P1 | context | AI coding assistants, e.g. GitHub Copilot and ChatGPT | make development work faster | - | hedge: none | rel: - | cite: none in draft | num: -
P1 | gap | their effect on code quality in the long run | little studied | - | hedge: none | rel: set against P1-1 (speed gain known, quality effect not) | cite: none in draft | num: -
P1 | method | our empirical study | mines 1,247 open-source repositories, over 3.2 million commits, for self-admitted technical debt (SATD) in code produced with AI help | - | hedge: none | rel: addresses P1-2 | cite: - | num: 1,247; over 3.2 million
P1 | result | AI-assisted commits | introduce SATD 1.8 times as often | vs. human-authored commits | hedge: none | rel: main finding | cite: - | num: 1.8 times
P1 | result | SATD in AI-assisted commits | design debt and test debt are the kinds that stand out | - | hedge: none | rel: breaks down P1-4 | cite: - | num: - | note: shares per kind not given
P1 | result | developers | often take AI suggestions with little review | - | hedge: "frequently" | rel: - | cite: - | num: - | note: how this was observed is not specified
P1 | interpretation | AI coding assistants | may hurt the sustainability of software in the long run | set against the short-run speed gain in P1-1 | hedge: "may" | rel: draws on P1-4 and P1-6 | cite: - | num: - | note: productivity was not measured in the study; do not present it as a finding
P1 | contribution | DebtLens | pairs static analysis and large language model (LLM) reasoning to find AI-induced technical debt and rank it by priority | - | hedge: none | rel: responds to P1-4 to P1-7 | cite: - | num: -
P1 | result | DebtLens | F1-score of 0.87, above the strongest existing baselines | - | hedge: none | rel: - | cite: - | num: 0.87 | note: baselines and test data not specified; no significance test reported, so do not call the difference significant
