SECTION: related work section of a fuzzing paper (an LLM-based fuzzer steered by coverage feedback; top-tier software engineering or security conference); American spelling
MODE: specifics
LENGTH: about 313 words, never more than 344 words
FROZEN: run-in labels LLM-based Fuzzing and Coverage-guided Fuzzing; TitanFuzz [12]; FuzzGPT [13]; Fuzz4All [14]; ChatAFL [15]; AFL [16]; libFuzzer [17]; AFL++ [18]; directed fuzzing [19]; grammar-aware mutation [20]; symbolic execution [21]; Codex; PyTorch; TensorFlow; GCC; 24-hour; about 70%; about $0.002; GPT-4o-mini; one million; about $2,000; LLM-based fuzzing; coverage-guided; edge-case bugs; protocol fuzzing

LEDGER:
P1 (label: LLM-based Fuzzing) | prior work | TitanFuzz [12] | first to use LLMs to fuzz deep learning libraries, specifically the APIs of PyTorch and TensorFlow; Codex wrote its varied input programs | - | hedge: none | rel: - | cite: [12] | num: -
P1 (label: LLM-based Fuzzing) | prior work | FuzzGPT [13] | extends TitanFuzz on the same PyTorch and TensorFlow APIs: prompts LLMs for unusual programs, more likely to hit edge-case bugs | - | hedge: "more likely" | rel: builds on P1-1 | cite: [13] | num: -
P1 (label: LLM-based Fuzzing) | prior work | Fuzz4All [14] | general-purpose LLM-based fuzzing; shown to work across several languages and compilers | - | hedge: none | rel: - | cite: [14] | num: -
P1 (label: LLM-based Fuzzing) | prior work | ChatAFL [15] | protocol fuzzing: the LLM infers message grammars for protocol implementations, and these guide mutation; compilers and interpreters are not its target | - | hedge: none | rel: - | cite: [15] | num: -
P2 | gap | TitanFuzz and FuzzGPT | generate programs without any coverage feedback | - | hedge: none | rel: contrasts with P4 | cite: [12], [13] | num: -
P2 | gap | Fuzz4All | in our 24-hour runs on GCC, about 70% of its generation budget went to inputs that only exercised code already covered | - | hedge: "about" | rel: - | cite: [14] | num: 24-hour; about 70%
P2 | gap | the LLM-based fuzzers in P1 | target inputs that are syntactically valid and often ignore deeper semantic rules that decide how a program behaves | - | hedge: "primarily", "often" | rel: - | cite: - | num: -
P2 | gap | the same fuzzers | lean heavily on what the LLM already knows, which may be stale or incomplete for new targets | - | hedge: "may" | rel: - | cite: - | num: -
P2 | gap | cost of LLM queries | about $0.002 per generated input with GPT-4o-mini, so one million inputs a day would cost about $2,000; in practice LLM fuzzers therefore generate orders of magnitude fewer inputs than AFL++ | - | hedge: "about" | rel: - | cite: AFL++ [18] (first mention, cite here) | num: about $0.002; one million; about $2,000
P3 (label: Coverage-guided Fuzzing) | prior work | coverage-guided fuzzers: AFL [16], libFuzzer [17], AFL++ [18] | very effective at finding vulnerabilities in real-world programs | - | hedge: none | rel: - | cite: [16], [17], [18] | num: -
P3 (label: Coverage-guided Fuzzing) | prior work | these fuzzers | cheap instrumentation records coverage; evolutionary search mutates inputs toward paths not yet explored | - | hedge: none | rel: how P3-1 works | cite: - | num: -
P3 (label: Coverage-guided Fuzzing) | prior work | extensions | many proposed, e.g. directed fuzzing [19], grammar-aware mutation [20], and fuzzing combined with symbolic execution [21] | - | hedge: "Numerous" | rel: - | cite: [19], [20], [21] | num: -
P3 (label: Coverage-guided Fuzzing) | gap | coverage-guided fuzzers | have trouble producing inputs with complex structure, e.g. programs that have to follow a language's grammar and typing rules | - | hedge: none | rel: contrasts with P3-1 | cite: - | num: -
P4 | contribution | our fuzzer | joins LLM-driven generation with coverage-guided feedback | unlike the work in P1 to P3 | hedge: none | rel: answers P2-1 and P2-2 | cite: - | num: -
P4 | method | our fuzzer | summarizes uncovered branches as short natural-language hints and adds them to the next prompt, so generation moves toward code that tests rarely reach | - | hedge: none | rel: how P4-1 works | cite: - | num: -
