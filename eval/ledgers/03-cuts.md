# 03-related-work-fuzzing: step-2 cuts

Word count: tokens separated by spaces or em dashes that contain a letter or digit (bullet markers do not count).
Original 313 words. Step 2 cut 58 words (18.5%). After cuts 255 words.
Budgets: clean about 255, never more than 267 (1.05 x 255, rounded down). Specifics about 313, never more than 344 (1.1 x 313, rounded down).
S numbers count sentences in order, run-in labels excluded: P1 S1-S6, P2 S7-S10, P3 S11-S14, P4 S15-S16.

## Cuts (clean ledger)

| # | Where | Span cut (exact) | Class | Words | Why |
|---|---|---|---|---|---|
| 1 | P1 S1 | `The advent of large language models has opened new avenues for fuzz testing.` | Frame | 13 | Generic opener (§3 "opens new avenues"). |
| 2 | P1 S3 | `Building on this foundation,` | Padding | 4 | The relation to TitanFuzz is already stated by "enhanced this approach"; kept in the ledger as "builds on P1-1". |
| 3 | P1 S3 | `further` | Padding | 1 | Adds nothing. |
| 4 | P1 S6 | `These works collectively underscore the immense potential of LLMs in automating test generation.` | Closer | 13 | Praise closer (§4). |
| 5 | P2 S7 | `However, these approaches share several key limitations.` | Announcement | 7 | Announces the list; the contrast with P1 is kept as a relation. |
| 6 | P2 S8 | `First,` | Padding | 1 | List marker; each limitation is its own ledger line. |
| 7 | P2 S9 | `Second,` | Padding | 1 | List marker. |
| 8 | P2 S10 | `Third,` | Padding | 1 | List marker. |
| 9 | P3 S14 | `Despite their success,` | Restatement | 3 | Repeats S11's effectiveness claim; kept as the relation "contrasts with P3-1". |
| 10 | P4 S16 | `, combining the semantic awareness of language models with the systematic exploration of traditional fuzzers` | Restatement | 14 | Repeats S15 (LLM generation joined with coverage feedback). |

## Changes made in the ledger, not as span cuts
- S11 "remarkably effective": rendered as "very effective", same strength, on a cited claim.
- S10 "significant bottleneck" (not statistical): rendered as "major bottleneck".
- No hedge or quantifier changed ("primarily", "often", "may", "more likely", "Numerous" kept).

## Kept, flagged for the author
- S2 "pioneered": a priority claim; [12] supports the work, not necessarily that it was first.
- P2 limitations (S8-S10): general claims about the cited tools with no citation or measurement.
- S10 tail (practicality for continuous fuzzing campaigns): kept because it names the setting where the cost matters.
- S13 "Numerous" with three examples: kept as written.

## Not specified in the draft
- Evidence for each of the three P2 limitations.
- What exactly is fed back into the prompt in S16.

## Specifics ledger: differences
- Same 10 cuts. #5 (S7 announcement) stays cut; the specific gap lines now open P2 instead.
- Replaced by the specific version: S2 "deep learning libraries" becomes the APIs of PyTorch and TensorFlow (also for FuzzGPT in S3); S5 ChatAFL's use of protocol knowledge becomes the LLM inferring message grammars for protocol implementations, which guide mutation, plus "does not target compilers or interpreters"; S10 cost becomes about $0.002 per input with GPT-4o-mini, about $2,000 a day for one million inputs, hence orders of magnitude fewer inputs than AFL++; S16 "feeding coverage signals back into the prompt" becomes uncovered branches summarized as short natural-language hints added to the next prompt.
- Added gap lines at the top of P2 (they are the gap the paper's approach answers): TitanFuzz and FuzzGPT use no coverage feedback; in the authors' 24-hour runs on GCC, Fuzz4All spent about 70% of its generation budget on inputs that only exercised already-covered code. P4-1 now records that it answers these two lines.
- AFL++ is first mentioned in P2 in the specifics ledger, so its marker [18] goes there as well as in P3.
- Author answers not used: none.
- Still open: the three original P2 limitations still have no citation; the $2,000 figure is the authors' estimate.
