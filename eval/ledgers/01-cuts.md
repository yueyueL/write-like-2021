# 01-abstract-se: step-2 cuts

Word count: tokens separated by spaces or em dashes that contain a letter or digit (bullet markers do not count).
Original 221 words. Step 2 cut 94 words (42.5%). After cuts 127 words.
Budgets: clean about 127, never more than 133 (1.05 x 127, rounded down). Specifics about 221, never more than 243 (1.1 x 221, rounded down).
S numbers count the sample's sentences in order (S1 to S10).

## Cuts (clean ledger)

| # | Where | Span cut (exact) | Class | Words | Why |
|---|---|---|---|---|---|
| 1 | S1 | `Large Language Models (LLMs) have emerged as transformative tools in software development, fundamentally reshaping how developers write, review, and maintain code.` | Frame | 21 | Generic opener with no fact of this paper. The abbreviation LLM stays in FROZEN and is spelled out at its first use in the ledger. |
| 2 | S3 | `In this paper, we delve into the intricate relationship between AI-assisted development and technical debt accumulation.` | Announcement | 16 | Names the topic that S4 then states with its data. |
| 3 | S4 | `meticulously` | Padding | 1 | Self-praise. |
| 4 | S5 | `Our findings reveal that` | Padding | 4 | Lead-in to the result. |
| 5 | S6 | `Furthermore,` | Padding | 1 | Additive connective. |
| 6 | S6 | `, leading to a gradual erosion of code maintainability` | Spelled-out step | 8 | Uncited, unhedged consequence; S7 keeps the hedged version of the same point. |
| 7 | S7 | `Notably, our analysis uncovers a pivotal trade-off:` | Announcement | 7 | Colon reveal; the claim after it is kept. |
| 8 | S7 | `inadvertently` | Padding | 1 | Changes neither the claim nor its strength. |
| 9 | S8 | `To address these challenges,` | Frame | 4 | Stock aim link; the ledger keeps the relation (DebtLens responds to the findings). |
| 10 | S8 | `novel` | Padding | 1 | Hype (§7). |
| 11 | S8 | `seamlessly` | Padding | 1 | Hype (§9). |
| 12 | S9 | `Extensive experiments demonstrate that` | Padding | 4 | Hype lead-in (§7); the result itself is kept. |
| 13 | S10 | `Our work sheds light on the hidden costs of AI-assisted programming and paves the way for more responsible integration of LLMs into software engineering practice.` | Closer | 25 | Significance boilerplate (§3). |

## Changes made in the ledger, not as span cuts (reported per Rule 2)
- S2 "remarkable capabilities": unsupported hype about the assistants; not carried. The claim that they speed up development is kept.
- S4 "comprehensive": hype (§7); not carried. Not span-cut because removing it would leave "a empirical".
- S5 "particularly prevalent": rendered as "the kinds that stand out", same strength.
- S9 "significantly": no test is reported, so the ledger states the comparison without significance (strength lowered, reported).
- S9 "state-of-the-art": kept as "the strongest existing baselines" and flagged as unnamed.
- S7 while-clause ("short-term productivity"): kept, not cut, because cutting it would leave "they" pointing at the developers of S6. In the ledger it appears as the contrast with P1-1, not as a second claim.

## Kept, flagged for the author
- S2 gap: generic wording, but it is the paper's gap; kept with only what the draft states.
- S7 interpretation: productivity was not measured, so the ledger keeps it as a hedged interpretation and tells the writer not to present productivity as a finding.

## Not specified in the draft
- Which baselines DebtLens beat, on what data, and whether the difference was tested.
- How AI-assisted commits were identified and how SATD was detected.
- How "acceptance without thorough review" was observed; the shares of design and test debt.

## Specifics ledger: differences
- Same 13 cuts. No author answer gives a fact for the S1 opener, the S3 announcement, or the S10 closer, so they stay cut.
- Sample claims replaced by the author's specific version (not repeated): S5 ratio now carries 6.3% vs. 3.5% (the 1.8 ratio); S5 "design and test debt prevalent" becomes 38% and 27%; S6 "developers accept suggestions without thorough review" becomes 62% vs. 41% of pull requests merged without a single review comment; S9 F1 0.87 is now on 2,000 held-out comments against the CodeBERT baseline at 0.71.
- Author facts attached to the S4 study line, because they define the study's two variables: January 2021 to June 2025; 41,906 AI-assisted commits identified from co-author trailers and commit-message markers; the fine-tuned SATD classifier (macro-F1 0.81 on 1,500 labeled comments).
- Added result from the author's "what surprised us": test debt, not design debt, grew fastest in the second half of 2024 (relation: unexpected).
- Author answers not used: none.
- "significantly" stays dropped: the author gives 0.87 vs. 0.71 but no test.
- Still open: whether the test-debt growth refers to AI-assisted commits only or to all commits.
