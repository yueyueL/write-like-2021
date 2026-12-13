# Tasks for Claude in Chrome (or any browser agent that can open local pages)

Setup, done once by the person: the kit server is running (`python3 eval/browser-agent/kit_server.py`), GPTZero and claude.ai are logged in, and the Write Like 2021 skill is installed in claude.ai (Settings, Capabilities, Skills, upload `dist/write-like-2021-skill.zip`). Before Task 6, upload the new zip (version 1.1.0, which adds proofread mode) in place of the old one.

The agent reads every kit file at `http://127.0.0.1:8765/file/<path>` and saves every result at `http://127.0.0.1:8765/submit`: GPTZero rows with the CSV form, texts with the text form. `http://127.0.0.1:8765/results` shows what is saved. Paste one task at a time.

GPTZero use: about 70,000 words for tasks 1 to 5, and about 18,000 for task 6.

---

## Task 0: check access (no GPTZero words)

```text
Open http://127.0.0.1:8765 and read START-HERE.md and SKILL.md there (links on the page). Then open new tabs
for https://app.gptzero.me and https://claude.ai. Tell me: (1) whether GPTZero is logged in, and its plan and
remaining word allowance if shown; (2) whether claude.ai is logged in, which models its model picker offers,
and whether "Write Like 2021" appears under Settings, Capabilities, Skills; (3) that you can open
http://127.0.0.1:8765/submit and see two forms. Do not scan or save anything yet.
```

## Task 1: GPTZero on the existing benchmark (49 texts, about 26,000 words)

```text
Read http://127.0.0.1:8765/file/eval/browser-agent/START-HERE.md first and follow it. Scan every text below with
GPTZero, twice each (run 1 and run 2). Read each text at http://127.0.0.1:8765/file/<path>.
- eval/samples/01-abstract-se.md ... 07-abstract-biomed.md     (condition: samples)
- the same seven file names under eval/outputs/blader-humanizer/, eval/outputs/aiscientists-academic-humanizer/,
  eval/outputs/matsui-humanizer-academic/, eval/outputs/ours-polish/, eval/outputs/ours-rebuild/, and
  eval/outputs/ours-rebuild-specifics/ (condition: the folder name)
The sample names are 01-abstract-se, 02-introduction-security, 03-related-work-fuzzing, 04-discussion-hci,
05-grant-significance, 06-fellowship-statement, 07-abstract-biomed. Before each scan, check that the pasted
text in GPTZero has the same number of words as the file. After finishing each condition (14 scans), save its
14 rows with the CSV form at http://127.0.0.1:8765/submit and confirm the page says OK. At the end, open
http://127.0.0.1:8765/results and report, for each condition, how many texts GPTZero called ai, mixed, and
human, and which kinds of sentences it highlighted most often.
```

## Task 2: false-positive check on human writing (16 texts, about 7,000 words)

```text
Follow START-HERE.md. Scan each of the 16 human-written abstracts eval/human/h01-cs-CR.md ... h16-q-bio-PE.md
(the list is in eval/human/SOURCES.md) with GPTZero, twice each, under condition "human". They were written in
2019 and 2020, before ChatGPT, so any ai or mixed verdict is a false positive. Save the rows with the CSV form
(in two batches of 16) and report how many were called ai, mixed, and human, and what the flagged ones have in
common.
```

## Task 3: real use in claude.ai, plus a blind writer on another Claude model (21 texts, about 12,000 words)

```text
Follow START-HERE.md. Produce three new conditions in claude.ai, using a NEW chat for every text, then scan all
their texts twice with GPTZero.

A. claude-web-rebuild: default model, skill installed. Send: "Use the write-like-2021 skill in rebuild mode.
   I drafted this with ChatGPT. Give me clean text: no placeholders, no questions. Return only the rewritten
   section." followed by the text of eval/samples/NN-*.md (NN = 01 to 07).
B. claude-web-rebuild-specifics: the same, but send: "Use the write-like-2021 skill in rebuild mode. I drafted
   this with ChatGPT. My answers to your interview questions are below the draft; use them and do not ask more
   questions. Return only the rewritten section." followed by the sample, then a line "My answers:", then the
   text of eval/author-notes/NN-*.md.
C. claude-web-blind-writer-alt: choose a DIFFERENT model in the model picker from the default (prefer the
   smallest one offered). Paste the part of prompts/blind-writer.md below its "---" line, with the blocks
   filled from eval/ledgers/NN-specifics.md: {SECTION TYPE} = its SECTION line; {LEDGER} = its FROZEN line plus
   its LEDGER lines; {VOICE PROFILE} = "none: write in the plain register of a careful researcher in this
   field"; {N} and the maximum from its LENGTH line.

Copy only the rewritten section from each reply (drop any preface, change list, checks, or questions). Save
each text with the text form as eval/outputs/<condition>/<sample file name>, then scan it twice and save the
rows. Write the model name, as claude.ai shows it, in the notes of the first row of each condition. Report how
A, B, and C compare with each other and with ours-rebuild and ours-rebuild-specifics from Task 1, and whether
claude.ai actually used the skill (it usually shows when a skill is used).
```

## Task 4: a held-out set the skill has never seen (30 texts, about 19,000 words)

```text
Follow START-HERE.md. Build ten new test cases in claude.ai, then measure them.

1. Drafts: in ten NEW chats, alternating between two models if more than one is offered, ask plainly for each
   draft, for example "Write the introduction of a paper about <topic>. About 320 words." Do not mention the
   skill, and if claude.ai shows that a skill was used, discard that draft and ask again in a new chat.
   Genres and topics (the project names and numbers are invented test data):
   (1) ML paper abstract on calibration of medical image classifiers, (2) systems or security paper
   introduction on firmware update attacks, (3) public-health discussion with a limitations paragraph on school
   vaccination uptake, (4) education literature review paragraph on peer tutoring, (5) history paper
   introduction on 19th-century port cities, (6) NIH-style Specific Aims page on wearable sleep sensors,
   (7) fellowship research statement on soil microbiomes, (8) response to three reviewer comments for a robotics
   paper, (9) materials-chemistry results and discussion on a battery cathode, (10) cover letter to a journal
   editor for an economics paper.
2. Notes: for each draft, write fictional author notes yourself: five to seven specific facts the author would
   give in an interview (numbers, names, a decision and its reason, a surprise), consistent with the draft.
3. Save drafts as eval/heldout/samples/NN-<genre>.md and notes as eval/heldout/author-notes/NN-<genre>.md
   (genre in lowercase with hyphens, for example 01-ml-abstract). Scan the drafts twice (condition
   heldout-samples) and save the rows. Keep drafts GPTZero calls ai or mixed; replace any that come out human
   and say so.
4. Rewrites, each in a NEW chat with the skill and the default model: heldout-rebuild (the Task 3 A message)
   and heldout-rebuild-specifics (the Task 3 B message, with the notes as the answers). Save them under
   eval/heldout/outputs/<condition>/NN-<genre>.md.
5. Fidelity: compare each rewrite with its draft and notes. Every number and citation of the draft must
   survive, and every number in a rewrite must come from the draft or the notes. List any failures.
6. Scan the twenty rewrites twice and save the rows. Report the results.
```

## Task 5: find what still fails and propose fixes (small GPTZero use)

```text
Follow START-HERE.md. Read SKILL.md, references/rebuild.md, references/detectors.md, and prompts/blind-writer.md,
and open http://127.0.0.1:8765/results.

1. For every text from a Write Like 2021 condition (ours-*, claude-web-*, heldout-rebuild*) that GPTZero
   called ai or mixed, rescan it once and record the highlighted sentences. Classify each by the tell number in
   SKILL.md (§1 to §24), or as "new pattern", and count.
2. Propose at most five changes to SKILL.md or prompts/blind-writer.md. For each: the problem with at least two
   example sentences, the exact edit (old text -> new text), and why it should help a human reader as well as
   the detector.
3. Test each change: pick three failing texts that are NOT from eval/heldout. For "ab-old", run the installed
   skill in a new chat (the Task 3 A message). For "ab-new", paste the FULL edited SKILL.md into a new chat as
   the first message, with the line "Follow these instructions instead of any installed skill.", then send the
   same request. Save texts as eval/ab/<ab-old|ab-new>/<change number>-<sample>.md, scan each twice, and save
   the rows.
4. Rules: no tricks (typos, homoglyphs, invisible characters, rare synonyms); no change that drops, adds, or
   alters a fact, number, or citation; no change that only works by deleting content.
Save your proposals, with the A/B results and a keep, drop, or needs-more-testing recommendation for each, as
eval/ab/proposals/proposals.md, and summarize them in your reply.
```

## Task 6: correcting a human-written draft (64 texts, about 18,000 words)

Before pasting this task, the person uploads the new skill zip (version 1.1.0). If claude.ai offers incognito chats, the agent uses them, so no chat memory can reach the texts. To run the test without claude.ai, see `TASKS-AGY.md` (Antigravity).

```text
Follow START-HERE.md, then read http://127.0.0.1:8765/file/eval/own-writing/README.md. This task tests text a
person wrote. The 16 drafts in eval/own-writing/drafts/ (h01-cs-CR.md ... h16-q-bio-PE.md, the same file names
as eval/human/) are human-written abstracts with a few grammar errors added, like a non-native writer's draft.

Rules for claude.ai: one draft per chat, always a NEW chat. Send the step's one-line message, a blank line, and
the draft pasted exactly, and nothing else. Use incognito chats if claude.ai offers them; if the skill is not available in an incognito chat, use normal chats
for the skill steps and say so in your report. Work in the order below and save as you go. If claude.ai warns
that the usage limit is near, finish the current text, save everything, and stop with a report of what is done.

6.1 GPTZero on the drafts: scan each draft once (condition own-draft, run 1) and save the 16 rows.

6.2 own-proofread (the skill is on): for each draft send this line, a blank line, and the draft:
    Use the write-like-2021 skill in proofread mode. I wrote this abstract myself; English is not my first language.

6.3 Turn Write Like 2021 OFF in Settings, Capabilities, Skills (do not delete it). Then, for each draft:
    own-plain-polish:  Polish the English of this abstract.
    own-plain-grammar: Fix the grammar mistakes in this abstract. Do not change anything else.
    (that line, a blank line, the draft). If a reply shows that a skill was used, discard it, check that the
    skill is off, and redo the text in a new chat.

6.4 Optional, only if the usage limit allows: turn the skill back ON, then
    own-auto, drafts h01, h05, h09, h13 only:  Can you improve the English of this abstract? I wrote it myself.
    own-polish, drafts h01 to h08 only:  Use the write-like-2021 skill in polish mode. I wrote this abstract
    myself; English is not my first language.
    For own-auto, record whether the skill ran and which mode it named.

Saving: for every chat, save the whole reply as eval/own-writing/replies/<condition>/<draft file name>, and the
corrected abstract alone, from its first word to its last (no heading, quotes, notes, change list, or questions),
as eval/own-writing/outputs/<condition>/<draft file name>. If a reply has no single corrected abstract, save the
reply only and say so. Never edit a text by hand.

Scanning: scan every saved output once with GPTZero (run 1), as START-HERE.md describes, and save the rows after
each condition. Rescan once (run 2) any text whose verdict is mixed or whose confidence is not "highly
confident". In notes, after the first highlighted sentence, add GPTZero's headline and any tag in square
brackets, for example [GPTZero headline: Possible AI Paraphrasing] or [tag: AI Polished]. In the notes of the
first row of each claude.ai condition, add the model name that claude.ai shows.

Report at the end: for each condition, how many texts GPTZero called human, mixed, and AI, and how many carried
an AI Polished tag or a paraphrasing headline; for each skill step, whether the skill ran and which mode it named;
and anything that failed or looked wrong.
```
