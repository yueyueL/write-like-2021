SECTION: related work section of a fuzzing paper (an LLM-based fuzzer steered by coverage feedback; top-tier software engineering or security conference); American spelling
MODE: clean
LENGTH: about 255 words, never more than 267 words
FROZEN: run-in labels LLM-based Fuzzing and Coverage-guided Fuzzing; TitanFuzz [12]; FuzzGPT [13]; Fuzz4All [14]; ChatAFL [15]; AFL [16]; libFuzzer [17]; AFL++ [18]; directed fuzzing [19]; grammar-aware mutation [20]; symbolic execution [21]; Codex; LLM-based fuzzing; coverage-guided; edge-case bugs; protocol fuzzing

LEDGER:
P1 (label: LLM-based Fuzzing) | prior work | TitanFuzz [12] | first to use LLMs to fuzz deep learning libraries; Codex wrote its varied input programs | - | hedge: none | rel: - | cite: [12] | num: -
P1 (label: LLM-based Fuzzing) | prior work | FuzzGPT [13] | extends TitanFuzz: prompts LLMs for unusual programs, more likely to hit edge-case bugs | - | hedge: "more likely" | rel: builds on P1-1 | cite: [13] | num: -
P1 (label: LLM-based Fuzzing) | prior work | Fuzz4All [14] | general-purpose LLM-based fuzzing; shown to work across several languages and compilers | - | hedge: none | rel: - | cite: [14] | num: -
P1 (label: LLM-based Fuzzing) | prior work | ChatAFL [15] | protocol fuzzing with an LLM: mutations follow what the model knows about the protocol's specification | - | hedge: none | rel: - | cite: [15] | num: -
P2 | gap | the LLM-based fuzzers in P1 | target inputs that are syntactically valid and often ignore deeper semantic rules that decide how a program behaves | - | hedge: "primarily", "often" | rel: contrasts with P1 | cite: - | num: -
P2 | gap | the same fuzzers | lean heavily on what the LLM already knows, which may be stale or incomplete for new targets | - | hedge: "may" | rel: - | cite: - | num: -
P2 | gap | the same fuzzers | LLM queries at scale are expensive, a major bottleneck that makes these fuzzers less practical for continuous fuzzing | - | hedge: none | rel: - | cite: - | num: -
P3 (label: Coverage-guided Fuzzing) | prior work | coverage-guided fuzzers: AFL [16], libFuzzer [17], AFL++ [18] | very effective at finding vulnerabilities in real-world programs | - | hedge: none | rel: - | cite: [16], [17], [18] | num: -
P3 (label: Coverage-guided Fuzzing) | prior work | these fuzzers | cheap instrumentation records coverage; evolutionary search mutates inputs toward paths not yet explored | - | hedge: none | rel: how P3-1 works | cite: - | num: -
P3 (label: Coverage-guided Fuzzing) | prior work | extensions | many proposed, e.g. directed fuzzing [19], grammar-aware mutation [20], and fuzzing combined with symbolic execution [21] | - | hedge: "Numerous" | rel: - | cite: [19], [20], [21] | num: -
P3 (label: Coverage-guided Fuzzing) | gap | coverage-guided fuzzers | have trouble producing inputs with complex structure, e.g. programs that have to follow a language's grammar and typing rules | - | hedge: none | rel: contrasts with P3-1 | cite: - | num: -
P4 | contribution | our fuzzer | joins LLM-driven generation with coverage-guided feedback | unlike the work in P1 to P3 | hedge: none | rel: - | cite: - | num: -
P4 | method | our fuzzer | returns coverage data to the LLM through its prompt, so generation moves toward code that tests rarely reach | - | hedge: none | rel: how P4-1 works | cite: - | num: -
