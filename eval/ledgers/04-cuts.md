# 04-discussion-hci: step-2 cuts

Word count: tokens separated by spaces or em dashes that contain a letter or digit (bullet markers do not count).
Original 290 words. Step 2 cut 98 words (33.8%). After cuts 192 words.
Budgets: clean about 192, never more than 201 (1.05 x 192, rounded down). Specifics about 290, never more than 319 (1.1 x 290).
S numbers count sentences in order, run-in label excluded: P1 S1-S3, P2 S4-S7, P3 S8-S10, P4 S11-S15.

## Cuts (clean ledger)

| # | Where | Span cut (exact) | Class | Words | Why |
|---|---|---|---|---|---|
| 1 | P1 S1 | `Our findings point to a nuanced picture of how developers interact with AI coding assistants.` | Frame | 15 | Generic opener with no fact of this study. |
| 2 | P1 S2 | `On one hand,` | Padding | 3 | Contrast formula (§12); the contrast is kept as a relation in the ledger. |
| 3 | P1 S3 | `On the other hand, this efficiency came at a cost:` | Announcement | 10 | Colon reveal; the relation "cost of the speed" is kept in the ledger. |
| 4 | P2 S4 | `This tension between speed and scrutiny is perhaps the most important takeaway from our study.` | Closer | 15 | Restates P1 and rates its importance; its hedge goes with it. S5's "It" now points to the P1 contrast, recorded in the ledger. |
| 5 | P3 S8 | `These results have important implications for tool designers.` | Announcement | 8 | Announces S9. |
| 6 | P3 S10 | `Educators, too, should consider how to teach critical engagement with AI-generated code, not merely its use.` | Frame | 16 | An implication any study of coding assistants could state; carries no fact of this study. Candidate for the author. |
| 7 | P4 S11 | `Our study has several limitations.` | Announcement | 5 | Announces the list. |
| 8 | P4 S12 | `First,` | Padding | 1 | List marker. |
| 9 | P4 S13 | `Second,` | Padding | 1 | List marker. |
| 10 | P4 S14 | `Third,` | Padding | 1 | List marker. |
| 11 | P4 S15 | `Future work should explore longitudinal deployments, larger and more diverse samples, and a wider range of assistants to validate and extend our findings.` | Frame | 23 | Future-work boilerplate (§3, §5) that mirrors S12-S14; "longitudinal" is its only new element. |

## Changes made in the ledger, not as span cuts
- S3 "significantly less likely": kept as statistically significant (a controlled two-condition study), with the note that no test is named in this section.
- S5 "not only ... but also": rendered as "suggestion quality and also trust calibration", same claim.

## Kept, flagged for the author
- S12 "comparable to prior work": uncited.
- S9: three design ideas; kept because each is the authors' proposal, not a triad of synonyms.
- Limitations S12-S14 do not say which way each one would bias the results (§5).

## Not specified in the draft
- The test behind "significantly" in S3.
- Whether "most" in S2 means most assistant users or most participants.
- How many participants were collaborator-style or oracle-style, and how speed and correctness were judged for them.
- Which prior studies the sample size is compared with.

## Specifics ledger: differences
- Same 11 cuts. #6 (educators) and #11 (future work) stay cut: no author answer attaches a fact to them.
- Replaced by the specific version: S2 "26% faster" now carries the medians (31 vs. 42 minutes for the four tasks); S2 "most reported" becomes 19 of the 24 assistant users; S3 flaw becomes an SQL injection in a login handler, found by 7 of 24 vs. 15 of 24 (Fisher's exact test, p = 0.02), which also settles the unnamed test; S3 "several accepted suggestions" becomes five assistant users in exit interviews, two of whom had accepted the injected query; S6/S7 collaborator vs. oracle become the coded "verifiers" (ran, tested, or edited at least half of accepted suggestions; 10 of 24), six of the 10 vs. 1 of the other 14 finding the injection, and "not slower (median 33 vs. 30 minutes)".
- Added: the assistant's name and release, GitHub Copilot (May 2025 release), at first mention and in the single-assistant limitation; 24 participants per condition; 31 of the 48 participants were graduate students (attached to the sample limitation).
- Author answers not used: none.
- Flag for the author: "Verifiers were not slower (median 33 vs. 30 minutes)". If 33 is the verifiers' median they were 3 minutes slower; the author should say which median is whose and whether "not slower" means no significant difference. The ledger keeps the wording and the pair as given.
- Still open: the direction of bias from a mostly graduate-student sample.
