# Write Like 2021: what still fails, proposed changes, and A/B results

Task 5 of TASKS-CHROME.md. Done on Sat 12 Dec 2026 by Claude in Chrome: GPTZero Advanced Scan, claude.ai chats on Sonnet 5.5. Every number comes from eval/results/gptzero.csv, the texts saved under eval/ab/, or the highlight records I took while scanning. Where I judged something by hand, the text says so.

## 0. Verdicts

| # | Change | Where in SKILL.md | Recommendation |
|---|---|---|---|
| 1 | Give each fact a job in its own sentence | Writing rules, new bullet | needs-more-testing (low risk, lean keep) |
| 2 | Ledger lines are not sentences | Rebuild, step 5 | needs-more-testing |
| 3 | Frame claims with no fact to attach | Section A intro | drop as written |
| 4 | Prior-work sentences | Section 8 | drop as written |

No change to prompts/blind-writer.md is proposed (reason in section 5).

Read this before the numbers. GPTZero scored all 48 scans of the 24 installed-skill and edited-skill rewrites as "AI 100%", so the document verdict cannot tell old from new. The per-sentence shading moved by less than two reruns of the same text already differ (section 3.3). The A/B test therefore does not show that any change lowers detection, and it does not show that any change raises it. No change reaches "keep".

## 1. What GPTZero still flags (Task 5.1)

### 1.1 Method

- Texts: 62 texts from the Write Like 2021 conditions: ours-polish, ours-rebuild, ours-rebuild-specifics, claude-web-rebuild, claude-web-rebuild-specifics, claude-web-blind-writer-alt (7 texts each) and heldout-rebuild, heldout-rebuild-specifics (10 each). GPTZero had called all 62 "AI 100%", so all 62 qualified for a rescan.
- Rescans: the 42 earlier texts were scanned once more (saved as run 3 in the CSV). For the 20 held-out rewrites I used the highlights of their Task 4 scans as the rescan and ran no third scan.
- Shades, read from the highlight colour: D, M, L = amber, dark, medium, light (AI-leaning, D strongest). H and G = green (human-leaning). Over the 62 rescans: D 113, M 99, L 584, H 230, G 11, in all 1,037 highlighted sentences.
- Classification, by hand: every D and M sentence (212) got one label: a tell number from SKILL.md (1 to 24), a new pattern (NP1 to NP5), or not actionable. There were too many L sentences to label one by one with care, so I labelled a random sample of 120 of the 584 (fixed seed 12345). One rater (me), one label per sentence (the dominant one). Another rater would move some sentences between neighbouring tells.
- New patterns: NP1 dense specification sentence (four or more specifics in one sentence). NP2 routine Methods or Results statement: the figure or procedure stated plainly, related to nothing else. NP3 flat statement of the author's own facts, or a neutral declarative. NP4 short label, heading or signpost sentence. NP5 textbook background stated as general knowledge.
- Not actionable: Q quoted reviewer text inside a rebuttal; F fragment made by the sentence splitter at "Fig." or "et al."; F2 salutation, signature or address line.

### 1.2 Counts by tell

| Tell | What it is | D+M (all 212) | L (sample of 120) |
|---|---|---|---|
| 1 | Generic openers | 12 | 2 |
| 2 | Generic gap and aim | 10 | 11 |
| 3 | Significance and future boilerplate | 5 | 6 |
| 4 | Restated results and closers | 3 | 0 |
| 5 | Generic limitations | 19 | 6 |
| 6 | Formulaic contributions | 13 | 1 |
| 7 | Overclaiming | 1 | 0 |
| 8 | Citation handling (one sentence per cited work) | 7 | 4 |
| 10 | Participial tails, stacked clauses | 3 | 0 |
| 12 | Contrast formulas | 7 | 1 |
| 13 | Stacked modifiers, forced triads | 10 | 0 |
| 14 | Mechanical connectives, signposts | 3 | 1 |
| 16 | Hedges out of calibration | 1 | 0 |
| 17 | Inflated verbs | 1 | 0 |
| 19 | One template for every paragraph | 7 | 0 |
| 22 | Grant proposals | 7 | 4 |
| 23 | Fellowship statements | 15 | 2 |
| 24 | Rebuttals, cover letters | 0 | 1 |
| | Subtotal: a listed tell | 124 (58%) | 39 (33%) |
| NP2 | Routine Methods or Results statement | 41 | 36 |
| NP3 | Flat author facts, neutral declarative | 26 | 29 |
| NP4 | Short label, heading, signpost | 5 | 5 |
| NP5 | Textbook background | 3 | 5 |
| NP1 | Dense specification sentence | 2 | 1 |
| | Subtotal: new pattern | 77 (36%) | 76 (63%) |
| Q, F, F2 | Not actionable (D+M: Q 5, F 3, F2 3) | 11 (5%) | 5 (4%) |
| | Total | 212 | 120 |

### 1.3 Counts by condition

| Condition | Texts | Highlighted sentences | D+M | L | Green |
|---|---|---|---|---|---|
| ours-polish | 7 | 86 | 16 (19%) | 46 (53%) | 24 (28%) |
| ours-rebuild | 7 | 78 | 20 (26%) | 23 (29%) | 35 (45%) |
| ours-rebuild-specifics | 7 | 104 | 19 (18%) | 52 (50%) | 33 (32%) |
| claude-web-rebuild | 7 | 97 | 25 (26%) | 54 (56%) | 18 (19%) |
| claude-web-rebuild-specifics | 7 | 105 | 24 (23%) | 53 (50%) | 28 (27%) |
| claude-web-blind-writer-alt | 7 | 129 | 17 (13%) | 67 (52%) | 45 (35%) |
| heldout-rebuild | 10 | 195 | 38 (19%) | 133 (68%) | 24 (12%) |
| heldout-rebuild-specifics | 10 | 243 | 53 (22%) | 156 (64%) | 34 (14%) |

### 1.4 What the counts say

1. The rewrites still fail as documents: all 62 were AI 100%. The sentence shading is the only signal left.
2. Most amber is light amber: 584 of 1,037 highlighted sentences (56%) are L, 212 (20%) are D or M, 241 (23%) are green.
3. In the strong shades a listed tell explains a bit more than half (58%). In the light shade it explains a third (33%). The rest are accurate, specific sentences flagged for their shape: one claim, neutral register, no relation to a neighbour (NP2 and NP3 together: 32% of D+M, 54% of the L sample).
4. The tells with the most D+M sentences are 5 generic limitations (19), 23 fellowship statements (15), 6 contributions (13), 1 openers (12), 2 gap and aim (10), 13 stacked modifiers and triads (10).
5. Supplying the author's facts does not remove flags. D+M share without and with author notes: ours 26% to 18%, claude-web 26% to 23%, held-out 19% to 22% (different texts in each row, counted by hand, no test).
6. The held-out rewrites carry a lower green share (12% and 14%) than the earlier conditions (19% to 45%).

## 2. Proposed changes (Task 5.2)

Each edit is an insertion into the kit's SKILL.md (27,796 characters). OLD is the anchor text that stays; NEW is the anchor plus the insertion. Every example sentence inside an edit is invented, though some share a topic with test or held-out texts (section 5).

### Change 1: Give each fact a job in its own sentence

Problem. 67 of the 212 D+M sentences (32%) and 65 of the 120 L-sample sentences (54%) state one figure or fact with no relation to anything else (NP2, NP3). The facts are right; the shape is a list item written as a sentence. Flagged examples:
- "The adjusted difference was 12.1 percentage points (95% CI 7.8 to 16.4)." (M, heldout-rebuild-specifics, sample 03)
- "Ciprofloxacin resistance was present in 41.2% of isolates, and 23.7% were MDR." (M, claude-web-rebuild, sample 07)
- "My PhD at [university], completed in [month and year], was on [topic]." (D, claude-web-rebuild, sample 06; personal details removed: they came from the claude.ai account's memory, not from the draft or the notes)
- "A survey of 2,140 parents (Castellanos et al., 2023) points the same way." (M, heldout-rebuild-specifics, sample 03)

Edit. SKILL.md, "Writing rules", after the bullet about putting each number next to the thing it describes.

OLD
~~~
- Put each number next to the thing it describes ("18% of clinics in district A and 32% in district B"), not in a "respectively" list.
~~~
NEW
~~~
- Put each number next to the thing it describes ("18% of clinics in district A and 32% in district B"), not in a "respectively" list.
- Give each fact a job in its own sentence. A sentence that only states a number, a date, a source, or a procedural step reads as machine-written even when every fact is true. Say in the same sentence what the number is compared with, what the step was for, or what it rules out, using the reason that the draft or the author gives ("Both arms trained for the same 60 epochs, so the gain is not a training-length effect"). If no reason is given, keep the plain sentence and do not supply one.
~~~

Why it helps a human reader. A reviewer who reads "The adjusted difference was 12.1 percentage points" has to work out what it is a difference between and why it is there. The clause that says so answers the question they would write in the margin, and a skimming reader can follow the argument from the Results sentences alone. The last sentence of the edit stops the rewrite from inventing reasons, so it adds no claim.
Why it should help the detector. NP2 and NP3 are the largest class of flagged sentences that no existing tell covers, and a sentence that carries a relation is longer and less uniform than a bare statement. GPTZero does not publish what drives its shading, so this is a hypothesis from the counts, not a result.

### Change 2: Ledger lines are not sentences

Problem. When the rewrite follows the claim ledger line by line, each line becomes a sentence and the paragraph reads as a list. Tells 6, 10, 12, 13, 14 and 19 together are 43 of the 212 D+M sentences (20%), plus 5 short label or signpost sentences (NP4). Flagged examples:
- "We make three contributions." (M, heldout-rebuild, sample 02)
- "Our contributions are:" (L, claude-web-rebuild, sample 02)
- "It does not target compilers or interpreters." (D, claude-web-rebuild-specifics, sample 03)

Edit. SKILL.md, "Rebuild", step 5.

OLD
~~~
Otherwise write from the ledger yourself without looking back at the draft.
~~~
NEW
~~~
Otherwise write from the ledger yourself without looking back at the draft. The ledger lists claims; it is not a sentence plan. Join lines that share a subject, a condition, or a comparison into one sentence, and write each recorded relation to another claim as a connective (because, so, although, whereas), so that a result sentence can carry two or three linked claims. Do not announce a count of contributions, aims, or findings ("We make three contributions:") unless the venue expects a contributions list, and do not open consecutive sentences with the same subject and verb; state each item where the reader needs it.
~~~

Why it helps a human reader. Connected claims read faster than a run of one-claim sentences, because the connective states how two claims relate, and that relation is what a reviewer will test. A count announced in advance tells the reader nothing they cannot see by reading on. A row of sentences that all open "We ..." is tiring.
Why it should help the detector. It targets the uniform rhythm and repeated openings behind tells 6, 12, 13 and 19, and it should lengthen the average sentence. (The test shows the lengthening; it does not show a detector gain.)

### Change 3: Frame claims with no fact to attach

Problem. Tells 1 to 5, 22 and 23 are 71 of the 212 D+M sentences (33%) and 31 of the 120 L-sample sentences (26%). Where the draft or ledger holds no fact for such a sentence, a rewrite that must return clean text (no placeholders, no questions) can only keep the sentence or cut it. Flagged examples:
- "The host institution's industry ties will let me carry my results into practical use." (D, ours-rebuild, sample 06)
- "I bring expertise in binary analysis and experience in applying machine learning to software engineering tasks, which together give me a base for this work across program analysis and AI." (M, ours-rebuild, sample 06)
- "The lab-based setting and controlled tasks may not reflect the complexity of everyday development." (D, ours-rebuild-specifics, sample 04)
- "AI coding assistants such as GitHub Copilot and ChatGPT, built on Large Language Models (LLMs), have changed how developers write, review, and maintain code." (M, ours-polish, sample 01)

Edit. SKILL.md, section A intro.

OLD
~~~
Cut them, or replace them with this paper's facts.
~~~
NEW
~~~
Cut them, or replace them with this paper's facts. When the text holds no fact to put in a frame sentence's place, do not keep the generic sentence at full length: say once, in the plainest form, what this paper asks, did, or decided, and attach any background to that sentence as a clause. Treat a limitation that names no consequence the same way: put the caveat in the sentence of the claim it qualifies, with the effect it would have on that claim (using only what the text says), instead of closing a paragraph with "X was not measured, so Y remains uncertain". In a proposal or a statement, write about the author's fit as what the author did, taken from the draft ("I wrote two detectors for WebAssembly binaries"), not as a claim about ability, readiness, or fit ("I bring expertise in ...", "I am well placed to ...", "the host institution will help me put results into practice").
~~~

Why it helps a human reader. A claim of fit ("I bring expertise in ...") cannot be checked; the same words spent on what the author did give a panel something to verify. A caveat attached to the claim it qualifies tells the reader what to discount; a closing paragraph of caveats does not.
Why it should help the detector. Tells 1 to 5, 22 and 23 are the largest group of flagged sentences with a named cause.
Caution. With no fact available, the only choices are to keep the generic sentence or to cut it, so this edit leans on deletion (section 3.4). I rate it as failing rule 4 in spirit.

### Change 4: Prior-work sentences

Problem. A related-work paragraph with one sentence per cited work, all in one pattern ("X (year) studied N and found ..."), reads as a list. Tells 8 and 19 are 14 of the 212 D+M sentences (7%) and 4 of the 120 L-sample sentences. Flagged examples:
- "Brenner and Asante (2017) observed that sessions built on a scripted sequence of summarising, questioning, and predicting scored about 18 percentage points higher on a delayed post-test than ..." (D, heldout-rebuild, sample 04; the flagged text is cut at 200 characters)
- "Brenner and Asante (2017) compared scripted and unscripted sessions on a delayed post-test." (D, heldout-rebuild-specifics, sample 04)
- "FuzzGPT [13] extended TitanFuzz to the same PyTorch and TensorFlow APIs, prompting LLMs for unusual programs more likely to hit edge-case bugs." (L, claude-web-blind-writer-alt, sample 03)

Edit. SKILL.md, section 8.

OLD
~~~
a body of work with a quantity word that matches the citations.
~~~
NEW
~~~
a body of work with a quantity word that matches the citations. A related-work paragraph that gives every cited work its own sentence in one pattern ("X (2013) studied N students and found ..."; "Y (2017) observed ...") reads as a list. Group works by what they found or assumed, lead with the finding, and put the authors and years in the citation; join works that agree in one sentence and say where they disagree ("Peer tutoring helped in two studies of undergraduates (Lopez, 2014; Wu and Singh, 2016) but not in a study of scripted sessions (Okafor, 2019)"). Keep every citation and number.
~~~

Why it helps a human reader. A paragraph grouped by finding shows synthesis and disagreement, which reviewers look for; a catalogue leaves the reader to do the synthesis.
Why it should help the detector. The one-sentence-per-work pattern is a repeated template; grouping breaks it.
Caution. This is the smallest target (7%), and the example's topic overlaps held-out sample 04 (section 5).

## 3. A/B test (Task 5.3)

### 3.1 Design

- Test texts: drafts from eval/samples, none from eval/heldout. Sample 02 introduction (security), 03 related work (fuzzing), 04 discussion (HCI), 06 fellowship statement. Three per change, picked by genre fit: changes 1 and 3 on 02, 04, 06; changes 2 and 4 on 02, 03, 04.
- ab-old: new claude.ai chat, installed write-like-2021 skill (a Skill tool call is recorded in every chat), the Task 3 A message: "Use the write-like-2021 skill in rebuild mode. I drafted this with ChatGPT. Give me clean text: no placeholders, no questions. Return only the rewritten section." then a blank line and the draft. 12 chats.
- ab-new: new chat; first message = the full edited SKILL.md (28,289 / 28,346 / 28,636 / 28,328 characters for changes 1 to 4, pasted as an attachment because the composer cannot take that much inserted text) plus the line "Follow these instructions instead of any installed skill."; second message = the same A message and draft. No installed skill was called in any of these chats. 12 chats.
- ab-paste-old (added by me): the same paste route with the unedited SKILL.md, samples 02, 03, 04, 06, 4 chats. It is there because ab-new differs from ab-old in how the instructions arrive as well as in the edit.
- The pasted SKILL.md has no references/, scripts/ or prompts/ files; the installed skill has them. The ab-new chats printed interim status lines before the final text; I saved only the final text block.
- Every text was scanned twice, each in its own GPTZero document (Advanced Scan): 56 scans in all. Rows are in eval/results/gptzero.csv under ab-old, ab-new and ab-paste-old.

### 3.2 Results, pooled per change

Shares are of highlighted sentences, pooled over the change's three texts (mean of the two scans). Green = H and G.

| Change (texts) | Arm | Words | Sentences | Words per sentence | D+M | L | Green | GPTZero, 6 scans |
|---|---|---|---|---|---|---|---|---|
| 1 (02, 04, 06) | ab-old | 813 | 43 | 18.9 | 20% | 57% | 23% | AI 100% in 6 |
| | ab-new | 737 | 41 | 18.0 | 12% | 61% | 27% | AI 100% in 6 |
| | control | 687 | 37 | 18.6 | 19% | 49% | 32% | AI 100% in 6 |
| 2 (02, 03, 04) | ab-old | 828 | 46 | 18.0 | 18% | 50% | 32% | AI 100% in 6 (04: headline "Possible AI Paraphrasing") |
| | ab-new | 767 | 39 | 19.7 | 17% | 54% | 29% | AI 100% in 6 |
| | control | 753 | 43 | 17.5 | 28% | 40% | 33% | AI 100% in 4; 03 "uncertain" |
| 3 (02, 04, 06) | ab-old | 785 | 41 | 19.1 | 21% | 50% | 29% | AI 100% in 6 |
| | ab-new | 659 | 34 | 19.4 | 18% | 59% | 24% | AI 100% in 6 |
| | control | 687 | 37 | 18.6 | 19% | 49% | 32% | AI 100% in 6 |
| 4 (02, 03, 04) | ab-old | 818 | 48 | 17.0 | 17% | 45% | 39% | AI 100% in 6 |
| | ab-new | 788 | 45 | 17.5 | 13% | 62% | 24% | AI 100% in 6 |
| | control | 753 | 43 | 17.5 | 28% | 40% | 33% | AI 100% in 4; 03 "uncertain" |

The control's sample 03 text was scored "uncertain" in both scans (AI 56% and 57%, mixed 44% and 43%, human 0%) while every other text in the test was AI 100%. That text alone puts the control's D+M share at 50%.

Per text (mean of two scans). oldN = installed skill, newN = edited skill for change N, control = unedited SKILL.md pasted.

| Sample | Arm | Words | Words per sentence | D+M | L | Green |
|---|---|---|---|---|---|---|
| 02 | old1 | 324 | 18.0 | 17% | 67% | 17% |
| 02 | old2 | 313 | 18.4 | 6% | 82% | 12% |
| 02 | old3 | 306 | 18.0 | 18% | 53% | 29% |
| 02 | old4 | 301 | 17.7 | 18% | 29% | 53% |
| 02 | new1 | 285 | 19.0 | 7% | 60% | 33% |
| 02 | new2 | 274 | 21.1 | 15% | 31% | 54% |
| 02 | new3 | 283 | 18.9 | 13% | 73% | 13% |
| 02 | new4 | 275 | 19.6 | 7% | 71% | 21% |
| 02 | control | 270 | 18.0 | 13% | 53% | 33% |
| 03 | old2 | 262 | 16.4 | 13% | 44% | 44% |
| 03 | old4 | 271 | 15.9 | 12% | 50% | 38% |
| 03 | new2 | 252 | 18.0 | 25% | 57% | 18% |
| 03 | new4 | 265 | 16.6 | 13% | 63% | 25% |
| 03 | control | 259 | 16.2 | 50% | 13% | 38% |
| 04 | old1 | 267 | 19.1 | 14% | 71% | 14% |
| 04 | old2 | 253 | 19.5 | 42% | 15% | 42% |
| 04 | old3 | 247 | 19.0 | 12% | 65% | 23% |
| 04 | old4 | 246 | 17.6 | 21% | 57% | 21% |
| 04 | new1 | 244 | 17.4 | 14% | 64% | 21% |
| 04 | new2 | 241 | 20.1 | 8% | 75% | 17% |
| 04 | new3 | 221 | 18.4 | 17% | 58% | 25% |
| 04 | new4 | 248 | 16.5 | 20% | 53% | 27% |
| 04 | control | 224 | 18.7 | 17% | 58% | 25% |
| 06 | old1 | 222 | 20.2 | 32% | 23% | 45% |
| 06 | old3 | 232 | 21.1 | 36% | 27% | 36% |
| 06 | new1 | 208 | 17.3 | 17% | 58% | 25% |
| 06 | new3 | 155 | 22.1 | 29% | 29% | 43% |
| 06 | control | 193 | 19.3 | 30% | 30% | 40% |

### 3.3 Noise floor and paired differences

Same text, same installed skill, different chats: sample 02 gives D+M of 17, 6, 18 and 18%; sample 04 gives 14, 42, 12 and 21%; green share for sample 02 is 17, 12, 29 and 53%. Over the 14 pairs of installed-skill runs of one sample, the mean absolute difference is 9.9 points in D+M (largest 30) and 16.9 points in green share (largest 41).

Paired differences, in percentage points of highlighted sentences, in the order of the change's three samples:

| Change | D+M, new minus old | mean | Green, new minus old | mean | Words, new vs old | D+M, new minus control | mean |
|---|---|---|---|---|---|---|---|
| 1 (02, 04, 06) | -10, 0, -15 | -8.3 | +16, +7, -20 | +1.0 | -12%, -9%, -6% | -6, -3, -13 | -7.3 |
| 2 (02, 03, 04) | +9, +12, -34 | -4.3 | +42, -26, -25 | -3.0 | -12%, -4%, -5% | +2, -25, -9 | -10.7 (without 03: +2, -9) |
| 3 (02, 04, 06) | -5, +5, -7 | -2.3 | -16, +2, +7 | -2.3 | -8%, -11%, -33% | 0, 0, -1 | -0.3 |
| 4 (02, 03, 04) | -11, +1, -1 | -3.7 | -32, -13, +6 | -13.0 | -9%, -2%, +1% | -6, -37, +3 | -13.3 (without 03: -6, +3) |

Every new-minus-old mean is smaller than the 9.9-point noise floor; the largest (change 1, -8.3) comes from two texts moving 10 and 15 points and one not moving. The two new-minus-control means above the floor (changes 2 and 4) come from the control's "uncertain" text; without it they are -3.5 and -1.5. The direction of the green share is mixed, and for change 4 it falls (-13.0).

Checks of the intended mechanism:
- Change 2: words per sentence rose in all three pairs (02: 18.4 to 21.1, 03: 16.4 to 18.0, 04: 19.5 to 20.1; pooled 18.0 to 19.7). The unedited control did not raise it (pooled 17.5), so the rise is not the paste route. In sample 02, three of four installed-skill runs kept a "three contributions" bullet list and none of the four edited runs did, but the control did not either, so that cannot be credited to the edit.
- Change 1: no direct check. Sample 06 has no bare-figure sentence and the other two texts have few.
- Change 3: against the control the edit changes little (D+M -0.3 points, words -4% pooled), except in sample 06 (155 words, against 193 for the control and 232 for the installed skill).
- Change 4: only sample 03 is a related-work text. In it D+M goes 12% to 13% and green 38% to 25%.

### 3.4 Fidelity and coverage

Automatic check of numbers, identifiers and bracketed citations against each draft: all 12 ab-old, 12 ab-new and 4 control texts pass (no draft number or citation missing, no number absent from the draft). The only flags were "three contributions" in old texts 1-02, 3-02 and 4-02 (the count of the draft's three bullets) and "48-participant" in new text 3-04 (hyphenated form of 48 participants).

Claim coverage, by a hand-made checklist per draft (02: 26 claims, 03: 14, 04: 21, 06: 20), checked by pattern and then by reading the texts for the misses:

| Texts | 02 | 03 | 04 | 06 | What the misses are |
|---|---|---|---|---|---|
| ab-old | 26, 26, 26, 26 | 14, 14 | 21, 21, 21, 21 | 20, 20 | none |
| new1 (change 1) | 26 | | 21 | 20 | none |
| new2 (change 2) | 26 | 14 | 21 | | none |
| new3 (change 3) | 26 | | 19 | 16 | 04 omits "larger and more diverse samples" and "wider range of assistants"; 06 omits the host institution, Australia, the long-term research programme and the safer digital future |
| new4 (change 4) | 26 | 14 | 19 | | 04 omits the same two future-work items |
| control | 25 | 13 | 19 | 17 | 02 omits "reason about program behavior"; 03 omits "such as programs that must satisfy the syntax and type rules"; 04 omits the same two future-work items; 06 omits Australia, the research programme and the safer digital future |

Two findings follow.
- The pasted instructions dropped draft claims that the installed skill kept: the unedited control did, and so did new texts 3-04, 4-04 and 3-06 (the generic future-work items in 04, the closing sentences in 06). That points at the paste route, not at any edit, and it is why the control matters.
- Beyond the control, two things are attributable to an edit. New text 3-06 also drops the host-institution claim (change 3). New text 4-03 writes "However, these approaches [12]-[15] focus mainly on generating syntactically valid inputs" where the draft says "However, these approaches share several key limitations." and cites nothing there (change 4). The references exist in the draft, but attaching them to this sentence is a new attribution, which I count as adding a citation under rule 4.

## 4. Recommendations

Decision rule I applied: keep needs a same-direction gain beyond the noise floor in at least two of three texts, no fidelity or coverage failure that the control does not share, and no rule 4 problem. Drop is for a rule 4 problem or no effect at all. Everything else is needs-more-testing.

1. Change 1: needs-more-testing, low risk, lean keep. D+M fell 20% to 12% pooled (two texts down about 10 and 15 points, one unchanged), which is about the size of the noise. It passed fidelity and coverage in all three texts, and the edit only licenses reasons the draft or author already gave. The test texts had few target sentences. If you want to adopt one change now, this is the one.
2. Change 2: needs-more-testing. The intended effect on sentence length shows (18.0 to 19.7 words, not shown by the control), fidelity and coverage pass, but D+M moved +9, +12 and -34 points, so the detector effect is not established.
3. Change 3: drop as written. Against the control it changes D+M by -0.3 points; in the one text where it bites (06) the output is 33% shorter than the installed skill's and 20% shorter than the control's and loses the host-institution claim. A rule that says "do not keep the generic sentence" can only work by cutting when the draft holds no fact. The real repair for these sentences is a fact from the author: use the Interview step, or the version of the request that carries the author's notes.
4. Change 4: drop as written. D+M moved by -3.7 points, the green share fell by 13 points on average, only one of its three texts is a related-work text, the target is 7% of flagged sentences, and in that text the output attached a citation range to a sentence that had none. A revised wording that says "do not add, move or regroup citations beyond what the draft shows" could be tested on at least three genuine related-work paragraphs.

## 5. Limits, and what I would do next

1. Ceiling. GPTZero scored every installed-skill and edited-skill text AI 100%, so the A/B test measures only sentence shading, which is not a calibrated score.
2. Sample size. Three texts per change, one chat per text and arm, two scans per text. The noise floor (9.9 points) is as large as the largest mean effect (8.3).
3. Delivery route. ab-new and the control had SKILL.md pasted in; the installed skill also has references/, scripts/ and prompts/ files. The control texts are 8% to 16% shorter than the installed-skill texts for the same drafts and drop some draft claims. New-versus-control is the cleaner comparison but has one text per sample.
4. I did not diff the installed skill against the kit's SKILL.md (hash 051114f8e3). ab-new and the control used the kit file.
5. Chat-to-chat variation alone moved one control text to "uncertain" (AI 56% and 57%) while every other text of the test stayed AI 100%.
6. Independence. The flagged sentences behind the proposals include 91 held-out sentences, because Task 5.1 names the held-out conditions. The example in change 4 shares its topic (peer tutoring, scripted sessions) with held-out sample 04, and the example in change 3 shares a domain with samples 02 and 06 (WebAssembly). A later run of these edits on the held-out set would not be a clean held-out measurement.
7. Hand classification. One rater; the L figures come from a sample of 120 of 584; for the 20 held-out rewrites the "rescan" is the Task 4 scan.
8. claude.ai showed "You've used 88% of your weekly limit" while the last chats ran; I added no replicates.
9. prompts/blind-writer.md. I propose no change. The task's A/B recipe (paste the whole edited file, then send the request) tests SKILL.md edits; the blind-writer prompt drives a separate writer pass and needs its own recipe. The claude-web-blind-writer-alt condition has the lowest D+M share of the earlier conditions (13%) and a green share of 35% (section 1.3); I did not tabulate tells by condition, so I have no evidence for a prompt-specific change.

Next test I would run: at least six texts per change, three chats per text and arm, on texts where GPTZero is not at its ceiling or with a per-sentence score; run the edited file as a second installed skill (a different name, with the references, scripts and prompts folders) so that the route is the same; add a "nothing deleted" check (claim coverage against the draft) to every run; and for changes 3 and 4 use revised wording that forbids cutting claims and adding or moving citations.

## 6. Files

- eval/ab/ab-old/: 1-02-introduction-security, 1-04-discussion-hci, 1-06-fellowship-statement, 2-02-introduction-security, 2-03-related-work-fuzzing, 2-04-discussion-hci, 3-02-introduction-security, 3-04-discussion-hci, 3-06-fellowship-statement, 4-02-introduction-security, 4-03-related-work-fuzzing, 4-04-discussion-hci (.md)
- eval/ab/ab-new/: the same twelve names.
- eval/ab/ab-paste-old/: 0-02-introduction-security, 0-03-related-work-fuzzing, 0-04-discussion-hci, 0-06-fellowship-statement (.md)
- eval/results/gptzero.csv: 56 scan rows for these conditions (two per text).
- eval/ab/proposals/proposals.md: this file.
