SECTION: abstract of an empirical software engineering paper that also presents a detection tool (top-tier software engineering conference); American spelling
MODE: specifics
LENGTH: about 221 words, never more than 243 words
FROZEN: AI coding assistants; GitHub Copilot; ChatGPT; 1,247; over 3.2 million; January 2021; June 2025; 41,906; self-admitted technical debt (SATD); macro-F1 0.81; 1,500; AI-assisted commits; human-authored commits; 6.3%; 3.5%; 1.8 times; design debt; test debt; 38%; 27%; second half of 2024; 62%; 41%; DebtLens; static analysis; large language model (LLM), spelled out at its first use; AI-induced technical debt; F1-score; 0.87; 2,000; CodeBERT; 0.71

LEDGER:
P1 | context | AI coding assistants, e.g. GitHub Copilot and ChatGPT | make development work faster | - | hedge: none | rel: - | cite: none in draft | num: -
P1 | gap | their effect on code quality in the long run | little studied | - | hedge: none | rel: set against P1-1 | cite: none in draft | num: -
P1 | method | our empirical study | mines 1,247 open-source repositories, over 3.2 million commits made between January 2021 and June 2025, for self-admitted technical debt (SATD) | - | hedge: none | rel: addresses P1-2 | cite: - | num: 1,247; over 3.2 million; January 2021; June 2025
P1 | method | AI-assisted commits | recognized from co-author trailers and from markers in commit messages; 41,906 of the 3.2 million | - | hedge: none | rel: defines the group compared in P1-6 | cite: - | num: 41,906; 3.2 million
P1 | method | SATD comments | detected with a classifier fine-tuned for this study | macro-F1 0.81 on a hand-labeled set of 1,500 comments | hedge: none | rel: - | cite: - | num: macro-F1 0.81; 1,500
P1 | result | SATD introduced | in 6.3% of AI-assisted commits and 3.5% of human-authored commits, so 1.8 times as often | - | hedge: none | rel: main finding | cite: - | num: 6.3%; 3.5%; 1.8 times
P1 | result | SATD in AI-assisted commits | 38% design debt, 27% test debt | - | hedge: none | rel: breaks down P1-6 | cite: - | num: 38%; 27%
P1 | result | test debt | grew fastest in the second half of 2024; design debt did not | - | hedge: none | rel: the authors did not expect this | cite: - | num: second half of 2024 | note: whether this holds for AI-assisted commits only or for all commits is not specified
P1 | result | pull requests containing AI-assisted commits | 62% merged without a single review comment | vs. 41% of other pull requests | hedge: none | rel: - | cite: - | num: 62%; 41%
P1 | interpretation | AI coding assistants | may hurt the sustainability of software in the long run | set against the short-run speed gain in P1-1 | hedge: "may" | rel: draws on P1-6 and P1-9 | cite: - | num: - | note: productivity was not measured in the study; do not present it as a finding
P1 | contribution | DebtLens | pairs static analysis and large language model (LLM) reasoning to find AI-induced technical debt and rank it by priority | - | hedge: none | rel: responds to P1-6 to P1-10 | cite: - | num: -
P1 | result | DebtLens | F1-score of 0.87 on a held-out set of 2,000 labeled comments | vs. 0.71 for the best baseline, a fine-tuned CodeBERT SATD detector | hedge: none | rel: - | cite: - | num: 0.87; 2,000; 0.71 | note: no significance test reported; do not call the difference significant
