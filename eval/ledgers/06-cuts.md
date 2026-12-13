# Sample 06 (fellowship statement): step-2 cuts

Sample: eval/samples/06-fellowship-statement.md, 314 words (wc -w). Word counts below count whitespace tokens that contain a letter or digit, so a leading comma is not a word. Sentences are numbered P<paragraph>S<sentence>. Ledger lines are cited as P<paragraph>-<line>.

## Step 1: frozen items in the sample

PhD; WebAssembly; ICSE; FSE; USENIX Security; Master's; AI (written once as "artificial intelligence"); large language models; Australia. There are no numbers, statistics, citations, or cross-references. Step 2 cuts the spans holding two of these: "large language models" (cut 8) and "Australia" (cut 16). The rest survive into both ledgers.

## Step 2: cuts

Both ledgers use the same 16 cuts.

| # | Where | Exact span cut | Class | Words | Reason |
|---|---|---|---|---|---|
| 1 | P1S2 | This experience sparked a deep curiosity that has shaped my academic journey ever since. | Restatement (kept: P1S1) | 14 | Repeats P1S1's point that the undergraduate discovery started the interest. Adds no event, date, number, or decision, only journey wording (§23). The interest's persistence is carried by P1S1 plus the PhD in P1S3. |
| 2 | P1S3 | novel | Padding | 1 | Self-praise; the publications carry the claim (§23). |
| 3 | P1S3 | top-tier | Padding | 1 | The venue names carry it. |
| 4 | P2S1 | Throughout my research career, I have demonstrated a strong commitment to both academic excellence and real-world impact. | Frame (also Announcement) | 17 | Self-description with adjectives (§23); previews P2S2 without a fact. It holds no event, decision, or reason, and the facts it sums up (publications, industry uptake, open release) are kept. |
| 5 | P2S2 | actively | Padding | 1 | Decorative adverb (§13). |
| 6 | P2S3 | , an experience that has deepened my appreciation for the importance of fostering the next generation of researchers | Closer | 17 | Mission-statement tail ("fostering the next generation", §23). SKILL.md's §23 example drops the same tail. The sentence now ends at "students." |
| 7 | P3S2 | critical | Padding | 1 | Inflated significance (§22). |
| 8 | P3S2 | , an area of growing importance as large language models become increasingly embedded in software development workflows | Frame | 16 | Generic "why now" that any proposal on AI-generated code could carry. Uncited, with no fact of this applicant. The sentence now ends at "code." |
| 9 | P3S3 | rigorous | Padding | 1 | Self-praise. |
| 10 | P4S1 | I am uniquely positioned to lead this research. | Frame (also Announcement) | 8 | Positioning formula (§23); the evidence follows in P4S2, which is kept. |
| 11 | P4S2 | strong | Padding | 1 | Self-evaluation of the fit. |
| 12 | P4S3 | world-class research environment and | Frame | 4 | Praise of the host (§22) that names nothing about it. The industry-ties reason in the same sentence is kept. |
| 13 | P4S3 | strong | Padding | 1 | Self-evaluation. |
| 14 | P4S3 | further | Padding | 1 | Listed padding word (rebuild.md). |
| 15 | P4S3 | meaningful | Padding | 1 | Mission wording (§23). |
| 16 | P4S4 | Ultimately, I am committed to building a research program that not only advances the state of the art but also contributes to a safer digital future for Australia and the world. | Closer (also Restatement of P3S1) | 31 | "Ultimately" closer with a mission statement ("a safer digital future", proposals.md). The goal it repeats (independence, own research line) is kept from P3S1. |

Total cut: 116 of 314 words (36.9%); 198 words remain. This is above the usual 20 to 30 percent because 4 of the 13 sentences are entirely frame or closer and most of the rest end in cliché tails. Every remaining sentence stays grammatical with at most a comma changed to a period (cuts 6 and 8).

## Kept despite the cliché (never cut: the author's history, decisions, motives)

- P1S1, "My passion for software security was ignited ...": kept as the origin of the interest (P1-1). The clean ledger keeps the draft's general lesson; the specifics ledger replaces it with the author's episode.
- P2S2: the industry uptake and the open release (P2-1, P2-2).
- P2S3, "had the privilege of mentoring several ...": kept as mentoring several undergraduate and Master's students (clean P2-3).
- P3S1, "represents a pivotal opportunity to establish myself ...": kept as the goal of becoming an independent researcher, with a research line joining program analysis and AI (P3-1).
- P3S2 and P3S3: topic, method, and payoff, keeping the hedge "aim" (P3 lines).
- P4S2: binary analysis expertise plus machine learning on software engineering problems, as the base for the project (P4-1).
- P4S3, rest of the sentence: the host's industry ties as the reason it helps carry results into use (P4-2).

## Wrapper words not carried into the ledgers

These are not step-2 cuts and are not counted in the 116; the facts inside them stay. They are: "My passion for ... was ignited"; "discovered how"; ", resulting in" (the venues get their own line); "contributed to the open-source community through the release of"; "had the privilege of"; "represents a pivotal opportunity to"; "ambitious" (self-description that cannot be cut as a span, because "an ambitious research agenda" would leave "an research agenda"); "at the intersection of"; "tackle the challenge of"; "ensure that ... do not come at the expense of"; "provides a foundation for this interdisciplinary endeavour"; "translate ... into impact".

## Closest calls

- Cut 1: the only content not in P1S1 is that the interest lasted and shaped later study. The ledger order (origin, then PhD) carries this. If the author wants the causal link spelled out, restore it.
- Cut 4: it reads as a motive ("commitment to ... real-world impact"), but it states no event, decision, or reason. Its content is the uptake and release facts in P2-1 and P2-2.
- Cut 8: it is the draft's only "why now", but it is a claim about the field, not about the author. The clean P3 payoff line (AI's productivity gains) still sets the scene. In the specifics ledger the author's pilot fills this slot.
- Cut 12: "research environment" names no group, facility, or person. Restore it if the author supplies one.

## Differences between the two ledgers

- Step 2: none. Both ledgers start from the same 198-word remainder and carry its 12 claims in the same order.
- Clean (06-clean.md): step 4 skipped, with no specifics and no [[ADD]] markers. Points the draft leaves open are marked "not specified": the partner companies, which tools and data sets, how many students, and venues beyond the three named.
- Specifics (06-specifics.md), new claim: the pilot, P3-3 (11 of 60 Copilot-generated C functions had a memory-safety bug, mostly missing bounds checks). It fills the slot cut 8 leaves. As a result, the clean ledger's P3-3 (method) and P3-4 (payoff) become P3-4 and P3-5.
- Specifics, vague claims replaced by the author's version (written into the predicate or condition):
  - P1-1: the general lesson becomes the buffer over-read episode in the third undergraduate year.
  - P2-1: unnamed partner companies (plural) become one security team at a cloud provider running WasmTyper in its module-scanning pipeline.
  - P2-3: "mentored several undergraduate and Master's students" becomes co-supervised two Master's theses and four honours projects.
- Specifics attached to claims otherwise kept as in clean (in the specific field):
  - P1-1: two weeks to find the cause.
  - P1-2: WasmTyper, type recovery.
  - P1-3: ICSE 2024, the USENIX Security 2025 follow-up on memory-safety checks, and FSE 2025 replace the bare venue list.
  - P2-2: about 140 forks.
  - P2-3: the honours student's Rust-to-Wasm results became a section of the FSE 2025 paper. This fills the slot cut 6 leaves, as in SKILL.md's §23 example.
  - P3-4: suggestion time, before the developer accepts the change.
  - P4-2: the school's partnership with two local software companies, with production code from year one. This is the specific behind the industry ties; cut 12 stays cut.
- Specifics: cuts 1, 10, and 16 get nothing in their place, and cut 4 is not restored. Its content arrives through P1-3, P2-1, and P2-2.
- Specifics, no detail in the author's answers, so the line is as in clean: career aim (P3-1), research topic (P3-2), payoff (P3-5), the machine learning experience (P4-1), the data sets (P2-2), and the topic of the FSE 2025 paper beyond the student's section.
- Specifics, wording guards added as notes:
  - WasmTyper is a type-recovery tool, so do not call it a vulnerability detector.
  - The pilot found bugs, not vulnerabilities.
  - "We" stays for the pilot.
  - Write "co-supervised", not "supervised".
  - Name no other industry users.
  - Give no total paper count.

## Length budgets

- Clean: N = 198 (314 - 116); M = 1.05 x 198 = 207.9, written as "never more than 207 words".
- Specifics: N = 314 (original); M = 1.1 x 314 = 345.4, written as "never more than 345 words".
