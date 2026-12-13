# 05-grant-significance: step-2 cuts

Word count: tokens separated by spaces or em dashes that contain a letter or digit (bullet markers do not count).
Original 290 words. Step 2 cut 99 words (34.1%). After cuts 191 words.
Budgets: clean about 191, never more than 200 (1.05 x 191, rounded down). Specifics about 290, never more than 319 (1.1 x 290).
S numbers count sentences in order, run-in labels excluded: P1 S1-S4, P2 S5-S7, P3 S8-S9, P4 S10-S14.

## Cuts (clean ledger)

| # | Where | Span cut (exact) | Class | Words | Why |
|---|---|---|---|---|---|
| 1 | P1 S1 | `Software supply chain attacks have emerged as one of the most pressing cybersecurity challenges of our time.` | Frame | 17 | Generic opener (§1, §22). |
| 2 | P2 S5 | `Despite significant investment in supply chain security, existing approaches remain fundamentally reactive.` | Frame | 12 | Generic gap (§2); S6 states the same point concretely (tools catch only known threats). |
| 3 | P2 S6 | `, leaving organisations exposed to novel attacks` | Spelled-out step | 6 | The obvious consequence of S6's main clause. |
| 4 | P2 S7 | `Furthermore,` | Padding | 1 | Additive connective. |
| 5 | P3 S9 | `By combining cutting-edge program analysis with machine learning, the project will deliver transformative capabilities that significantly enhance the security posture of Australian organisations.` | Frame | 23 | Impact boilerplate (§22); its method part (program analysis plus machine learning) is stated concretely in Innovation items 1 and 2. |
| 6 | P4 S10 | `The project is highly innovative in three key respects.` | Announcement | 9 | Announces the list (§13). "three" is a count of the items that follow, not data; all three items are kept. |
| 7 | P4 S11 | `First,` | Padding | 1 | List marker. |
| 8 | P4 S11 | `novel` | Padding | 1 | Hype (§7). |
| 9 | P4 S12 | `Second,` | Padding | 1 | List marker. |
| 10 | P4 S13 | `Third,` | Padding | 1 | List marker. |
| 11 | P4 S13 | `comprehensive` | Padding | 1 | Hype (§7). |
| 12 | P4 S14 | `Together, these innovations will position Australia at the forefront of software supply chain security research and deliver lasting benefits to industry, government, and the broader community.` | Closer | 26 | Grant closer (§22). |

## Changes made in the ledger, not as span cuts (reported per Rule 2)
- S3 "at an unprecedented rate": uncited superlative; dropped (strength lowered).
- S2 "devastating consequences": rendered as "the harm ... cause", with the draft's magnitudes (millions of systems, billions of dollars) kept.
- S7 "overwhelming volumes": rendered as "very large numbers".
- S8 "address this critical gap" and "innovative": §22 hype, not carried; not span-cut because the rest would not stay grammatical ("an proactive").
- S11 "pioneer": rendered as "a new technique the project will introduce".
- S13 "invaluable resource": rendered as "a resource other researchers can use"; not span-cut ("an resource").

## Kept, flagged for the author
- S4 (Australian infrastructure, government services, and tech sector especially exposed): the proposal's only national tie-in after the cuts, so it is kept, but the draft gives no evidence or comparison.
- S2 figures ("millions of systems", "billions of dollars") and S3 "hundreds of third-party packages": uncited.
- S2 groups Log4Shell with compromised dependencies; Log4Shell was a vulnerability in a dependency rather than an inserted compromise. The ledger keeps the draft's grouping; the author may want to check it.

## Not specified in the draft
- Sources for the incident costs and package counts.
- What the LLM-based detection would be more accurate than.
- Whether the benchmark will be released publicly.

## Specifics ledger: differences
- Same 12 cuts, except that two frame claims come back with the author's facts:
  - #3 (S6 tail, exposure to novel attacks) becomes the pilot: the prototype scanner flagged 37 of the 120,000 npm packages published in March 2025; 31 were confirmed malicious, and 23 of those matched no existing signature.
  - #5 (S9, benefit to Australian organisations) becomes the partners' commitment: both partner organisations will run the scanner on their build pipelines in year 2 (letters attached). The method half of S9 stays cut.
- Replaced by the specific version: S7 alert volume and alert fatigue become the interviews (nine security engineers at the two partners, a state government digital agency and a payments company; about 400 alerts a week, action on fewer than 5%); "many false positives" stays because the author's answer does not address it. S11 "captures the semantic intent of package code" becomes the comparison of install and first-run behaviour (network connections, file writes, spawned processes) with what the documentation and manifest declare. S13 benchmark becomes about 2,000 confirmed attacks from 2018 to 2025 with malicious code, clean version, and time to discovery.
- Author answers not used: none.
- Still open: the S4 national claim still has no evidence; the partners' location is not stated (the ledger does not call them Australian).
