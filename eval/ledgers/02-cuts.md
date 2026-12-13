# 02-introduction-security: step-2 cuts

Word count: tokens separated by spaces or em dashes that contain a letter or digit (bullet markers do not count).
Original 381 words. Step 2 cut 92 words (24.1%). After cuts 289 words.
Budgets: clean about 289, never more than 303 (1.05 x 289, rounded down). Specifics about 381, never more than 419 (1.1 x 381, rounded down).
S numbers count sentences in order: P1 S1-S3, P2 S4-S7, P3 S8-S11, P4 S12-S15, P5 S16-S18, then bullets B1-B3.

## Cuts (clean ledger)

| # | Where | Span cut (exact) | Class | Words | Why |
|---|---|---|---|---|---|
| 1 | P1 S1 | `WebAssembly (Wasm) has become a core part of the modern web platform.` | Frame | 12 | Generic opener (§1). The abbreviation moves to the first ledger line, which also resolves the "it" of S2. |
| 2 | P2 S4 | `This growth has a cost.` | Announcement | 5 | Announces the problem without stating it. |
| 3 | P2 S5 | `—and attackers have taken notice` | Announcement | 5 | Previews S6, which says what attackers hide in Wasm. |
| 4 | P2 S7 | `For security analysts, understanding what a Wasm module actually does is no longer optional; it is essential.` | Frame | 17 | Generic importance claim in a contrast formula (§12). |
| 5 | P3 S8 | `Decompilation offers a natural path forward.` | Frame | 6 | Stock transition; S9 says what decompilers do. |
| 6 | P4 S12 | `Recent advances in large language models (LLMs) suggest a promising alternative.` | Frame | 11 | Generic opener; its hedge goes with it. The abbreviation moves to the first kept use (S13). |
| 7 | P4 S13 | `, raising a natural question: can they bridge the gap between raw bytecode and human-readable source code?` | Frame | 16 | Rhetorical question (§2 "bridge the gap"); the sentence then ends with a period. S14 keeps the point that LLMs are being tried for decompilation. |
| 8 | P5 S16 | `the semantic precision of` | Restatement | 4 | S17 says what program analysis contributes. |
| 9 | P5 S16 | `the generative power of` | Restatement | 4 | S17 says what the LLM contributes. |
| 10 | P5 S18 | `Our contributions are as follows:` | Announcement | 5 | List announcement (§6). |
| 11 | P5 B1 | `**Hybrid decompilation pipeline:**` | Padding | 3 | Bold label (§6, §20). |
| 12 | P5 B2 | `**Recompilability guarantee:**` | Padding | 2 | Bold label. |
| 13 | P5 B3 | `**Comprehensive evaluation:**` | Padding | 2 | Bold label with hype. |

## Changes made in the ledger, not as span cuts
- B3 "substantial improvements": kept as "large gains", no figures in the draft.
- B2 "ensures": kept as a guarantee in the clean ledger, because nothing in the draft contradicts it.
- S6 "increasingly": kept as a trend, flagged as unsourced.

## Kept, flagged for the author
- S2 and S3 (design purpose, uses, runtimes): background any Wasm paper could state; kept because they carry checkable facts and names.
- S9 (what decompilers are for): generic, but it is the only link between the inspection problem in P2 and the decompilers in P3.
- S13 main clause (LLMs do well on code): uncited.
- S14 ("not straightforward"): kept as the topic of the LLM gap; merged with S15 in one ledger line.
- B1 partly repeats S17; kept because it adds how the two parts are joined (the LLM is conditioned on the recovered facts).

## Not specified in the draft
- Sources for the trend in S6 and for LLM performance in S13.
- Which existing tools WasmLift was compared with, on which measures, and by how much.

## Specifics ledger: differences
- Same 13 cuts. #4 (S7) stays cut; the author's motivating case now opens P2 and gives the importance in concrete terms. P2 order in the specifics ledger: case, then S5, then S6.
- Added case (P2): in 2024 the authors found a cryptominer in a Wasm module shipped with a browser extension that had about 200,000 users; the surrounding JavaScript looked harmless.
- Replaced by the specific version: S10 "verbose" becomes wasm2c turning that 300 KB module into about 41,000 lines of C; S10 "poorly typed" and S11 "data structures flattened into raw memory offsets" become wasm-decompile recovering no struct types, with every field access shown as an offset from a base pointer. The other S10/S11 claims stay (recompile failures, lost names, hidden control flow).
- Replaced: S14 "not straightforward" becomes the pilot (GPT-4o decompiling functions directly: recompiled for only 23% of 400 functions). S15's reasons stay.
- Replaced, strength lowered (reported): B2 "ensures the generated code compiles and passes differential tests" becomes an iterative repair loop whose outcome is 92% recompiling and 87% passing differential tests; the author's numbers contradict a guarantee.
- Added to B3: where the 1,500 binaries come from (npm packages, Chrome Web Store extensions, WAPM registry) and how readability was judged (16 security analysts, blind comparison).
- Author answers not used: none.
- Still open: baseline numbers for correctness; which functions the 92% and 87% refer to (the 23% pilot used 400 functions, so the ledger tells the writer not to compare them); size of the readability difference.
