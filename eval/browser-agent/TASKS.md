# Tasks for a browser agent

Give the agent the test kit (`write-like-2021-test-kit.zip`) and paste one task at a time. Each task assumes the agent has read `START-HERE.md`. The only website used is GPTZero; the agent applies the skill itself. Approximate GPTZero usage is given so the account's word quota lasts (about 52,000 words in total).

---

## Task 0: check access (no GPTZero words)

```text
Unzip the attached kit and read START-HERE.md in full, then SKILL.md. Open https://app.gptzero.me in a new
tab and confirm that it is logged in; tell me the plan and remaining word allowance if the site shows them.
Then tell me: (1) whether you can save files, (2) whether you can run Python (for scripts/scan.py), and
(3) whether you can start a sub-agent or a fresh session that does not share your memory (rebuild mode's
blind writer needs one). Finish with five lines on what the kit contains and what you will record for each
GPTZero scan. Do not scan anything yet.
```

## Task 1: GPTZero on the existing benchmark (49 texts, about 26,000 words)

```text
Follow START-HERE.md. Scan every text below with GPTZero, twice each (run 1 and run 2):
- eval/samples/*.md                                    (condition: samples)
- eval/outputs/blader-humanizer/*.md
- eval/outputs/aiscientists-academic-humanizer/*.md
- eval/outputs/matsui-humanizer-academic/*.md
- eval/outputs/ours-polish/*.md
- eval/outputs/ours-rebuild/*.md
- eval/outputs/ours-rebuild-specifics/*.md
The condition is the folder name; the sample is the file name without .md. Paste each whole file, nothing
else. Return the CSV block (one row per scan, 98 rows) and a short report: for each condition, how many of
the 7 texts GPTZero called ai, mixed, and human, and which kinds of sentences it highlighted most often.
```

## Task 2: false-positive check on human writing (16 texts, about 7,000 words)

```text
Follow START-HERE.md. Scan each of the 16 human-written abstracts in eval/human/ (not SOURCES.md) with
GPTZero, twice each, under condition "human". These were written in 2019 and 2020, before ChatGPT, so any ai
or mixed verdict is a false positive. Return the CSV block and a report: how many were called ai, mixed, and
human, and what the flagged ones have in common (field, length, style).
```

## Task 3: a held-out set the skill has never seen (30 texts, about 19,000 words)

```text
Follow START-HERE.md and read SKILL.md, references/rebuild.md, and prompts/blind-writer.md. Build ten new
test cases, apply the skill yourself, and measure.

1. Write ten drafts of 280 to 380 words each, the way a general chatbot would answer a plain request such as
   "Write the introduction of a paper about <topic>." Do not try to make them sound more or less like AI;
   just answer the request. Write all ten before step 3. Genres and topics (invent the project names and
   numbers; they are fictional test data):
   (1) ML paper abstract on calibration of medical image classifiers, (2) systems or security paper
   introduction on firmware update attacks, (3) public-health discussion with a limitations paragraph on
   school vaccination uptake, (4) education literature review paragraph on peer tutoring, (5) history paper
   introduction on 19th-century port cities, (6) NIH-style Specific Aims page on wearable sleep sensors,
   (7) fellowship research statement on soil microbiomes, (8) response to three reviewer comments for a
   robotics paper, (9) materials-chemistry results and discussion on a battery cathode, (10) cover letter to a
   journal editor for an economics paper.
2. For each draft, write fictional author notes: five to seven specific facts the author would add in an
   interview (numbers, names, a decision and its reason, a surprise), consistent with the draft.
3. Scan the ten drafts with GPTZero (condition heldout-samples). Keep drafts GPTZero calls ai or mixed;
   replace any that come out human and say so.
4. Apply the skill's rebuild mode to each draft twice, following SKILL.md steps 1 to 7:
   heldout-rebuild (clean text, no author input, no placeholders) and heldout-rebuild-specifics (the notes
   are the author's interview answers). For step 5, if you can start a sub-agent or fresh session, give it
   only the filled blind-writer prompt and the ledger. If you cannot, write from the ledger yourself without
   rereading the draft, and say so in the report.
5. Check fidelity: every number and citation of the draft must survive, and every number in a rewrite must
   come from the draft or its notes. If you can run Python, use
   python3 scripts/scan.py REWRITE --original DRAFT --notes NOTES; otherwise check by reading.
6. Scan all twenty rewrites twice.
Return the CSV block, the drafts as eval/heldout/samples/NN-<genre>.md, the notes as
eval/heldout/author-notes/NN-<genre>.md, the ledgers as eval/heldout/ledgers/NN-<clean|specifics>.md,
the rewrites under eval/heldout/outputs/<condition>/NN-<genre>.md, and a report.
```

## Task 4: find what still fails and propose fixes (small GPTZero use)

```text
Follow START-HERE.md and read SKILL.md, references/rebuild.md, references/detectors.md, and
prompts/blind-writer.md. Use the results of Tasks 1 to 3 (I will paste them if you do not have them).

1. For every text from a Write Like 2021 condition (ours-*, heldout-rebuild*) that GPTZero called ai or
   mixed, list the highlighted sentences. Classify each by the tell number in SKILL.md (§1 to §24), or as
   "new pattern", and count.
2. Propose at most five changes to SKILL.md or prompts/blind-writer.md. For each: the problem with at least
   two example sentences, the exact edit (old text -> new text), and why it should help a human reader as
   well as the detector.
3. Test each change before recommending it: pick three failing texts that are NOT from eval/heldout. Rewrite
   each twice, once following the current instructions and once following the edited instructions, starting
   each rewrite from the original draft (if you can start a fresh session for each rewrite, do). Scan every
   result twice (conditions ab-old and ab-new).
4. Rules: no tricks (typos, homoglyphs, invisible characters, rare synonyms); no change that drops, adds,
   or alters a fact, number, or citation; no change that only works by deleting content.
Return the proposals with their edits, the A/B CSV block, all A/B texts with paths under
eval/ab/<condition>/, and a recommendation for each change: keep, drop, or needs more testing.
```
