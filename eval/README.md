# Benchmark

A small, fully reproducible benchmark: seven AI-drafted academic passages, rewritten by three other humanizers and three modes of this one, then scored on GPTZero, on two local detector proxies, for AI-writing tells, and for fidelity to the original. A browser agent (Claude in Chrome) then used the skill inside claude.ai, built a held-out set of ten new drafts, and A/B-tested four candidate edits, with the protocol in `AGENTS.md` and the tasks in `browser-agent/TASKS-CHROME.md`. A second test, on correcting human-written drafts, is set up in `own-writing/`.

## Contents

| Path | What it holds |
|---|---|
| `samples/` | Seven AI-drafted passages: SE abstract, security introduction, fuzzing related work, HCI discussion with limitations, grant significance and innovation, fellowship personal statement, biomedical structured abstract (221 to 383 words each). |
| `author-notes/` | Fictional answers an author would give in interview mode, one file per sample. |
| `ledgers/` | Rebuild steps 1 to 4: `NN-clean.md` (no author input), `NN-specifics.md` (with the author notes), and `NN-cuts.md` (what step 2 removed). |
| `outputs/<condition>/` | One rewrite per sample per condition. Each file holds only the passage. |
| `human/` | Sixteen human-written arXiv abstracts from 2019 and 2020 (CC0), the controls for false positives; sources in `human/SOURCES.md`. |
| `pilot/` | Six hand-written variants used during design (vocabulary-only edit, rebuild, rebuild with specifics) for samples 04 and 06. |
| `heldout/` | Ten drafts that the browser agent had claude.ai write without the skill (ML abstract, security introduction, public-health discussion, education review, history introduction, NIH Specific Aims, fellowship statement, reviewer response, materials results, cover letter), fictional author notes, and their rebuilds. |
| `ab/` | A/B texts for four candidate edits (`ab-old`, `ab-new`, `ab-paste-old`) and the agent's failure analysis, `ab/proposals/proposals.md`. |
| `own-writing/` | The own-writing test: the sixteen human abstracts with 76 planted grammar errors (`drafts/`, `answer-key.json`), the seeded generator and the scorer, and after Task 6 the outputs and replies of each condition. Design, prompts, and status: `own-writing/README.md`. |
| `results/` | `gptzero.csv` (every GPTZero web scan; corrections are appended rows), `SUMMARY.md` (GPTZero tables from `report.py`), `OWN-WRITING.md` (the own-writing test, from `own-writing/score.py`), `local.csv` (detector proxies), `scan.csv` (tells and fidelity), `submissions.log` (what the browser agent saved, and when). |
| `prompts-used.md` | The exact instructions each agent received. |
| `report.py`, `scan_all.py`, `local_detectors.py` | Scripts that produce the tables. |

All projects, tools, people, and numbers in the samples and author notes are fictional. The samples keep the inaccuracies a real AI draft would carry (for example, sample 05 says the xz Utils backdoor affected millions of systems); the benchmark measures style and fidelity, and the skills are not expected to fact-check.

## Conditions

| Condition | What produced it |
|---|---|
| `samples` | The AI drafts themselves. |
| `blader-humanizer` | blader/humanizer v4.0.0, embedded mode. |
| `aiscientists-academic-humanizer` | AIScientists-Dev/academic-humanizer v0.3.3. |
| `matsui-humanizer-academic` | matsuikentaro1/humanizer_academic v3.1.0, which chose rebuild for 02 to 05 and edited 01, 06, and 07 in place. Its writer saw the ledger only in its own working memory (its option 3). |
| `ours-polish` | This skill, polish mode, clean output. |
| `ours-rebuild` | This skill, rebuild mode, no author input. Ledgers by one agent; text by a fresh agent that saw only `prompts/blind-writer.md` and the ledgers. |
| `ours-rebuild-specifics` | Same, with the fictional author answers attached in step 4. |
| `claude-web-rebuild`, `claude-web-rebuild-specifics` | The installed skill in claude.ai (Sonnet 5.5), one fresh chat per sample, asked for clean text without and with the author notes. |
| `claude-web-blind-writer-alt` | `prompts/blind-writer.md` and the specifics ledgers, in a fresh claude.ai chat on a second Claude model. |
| `heldout-samples`, `heldout-rebuild`, `heldout-rebuild-specifics` | The ten held-out drafts, and the installed skill's rebuilds of them without and with the author notes. |
| `ab-old`, `ab-new`, `ab-paste-old` | Task 5: installed skill; edited SKILL.md pasted into the chat; unedited SKILL.md pasted the same way (control). |
| `own-draft`, `own-proofread`, `own-plain-polish`, `own-plain-grammar`, `own-polish`, `own-auto` | The own-writing test, Claude route: the drafts, then each draft corrected in claude.ai with the skill's proofread mode, with plain "polish" or "fix the grammar" prompts, and optionally with polish mode or no mode named. See `own-writing/README.md`. |
| `own-gemini-*`, `own-chatgpt-*` (proofread, polish, grammar, auto-polish, skill-polish, auto) | The same test in the Gemini app or in ChatGPT: temporary chats with the skill's chat-app block (proofread, polish, or no mode named) or with the plain prompts. `-api` conditions (`own-gemini-api-*`, `own-openai-api-*`) send the same messages through an API; `-ab<N>` conditions test a variant of the block. |

The first seven conditions were each run by a fresh Claude Opus 5.5 agent that received only that skill's files and the samples. The rest were run in claude.ai by the browser agent.

## Results

### GPTZero (Advanced Scan, 2026-12-11 and 12)

Every text was scanned in its own GPTZero document, twice, and the 42 skill outputs of the first benchmark a third time. Per-sample tables: `results/SUMMARY.md`.

| Condition | Texts | Scans | Verdict | Mean AI |
|---|---|---|---|---|
| human | 16 | 32 | human 16/16 | 0% |
| samples | 7 | 14 | AI 7/7 | 100% |
| blader-humanizer | 7 | 14 | AI 7/7 | 100% |
| aiscientists-academic-humanizer | 7 | 14 | AI 7/7 | 100% |
| matsui-humanizer-academic | 7 | 14 | AI 7/7 | 100% |
| ours-polish | 7 | 21 | AI 7/7 | 100% |
| ours-rebuild | 7 | 21 | AI 7/7 | 100% |
| ours-rebuild-specifics | 7 | 21 | AI 7/7 | 100% |
| claude-web-rebuild | 7 | 21 | AI 7/7 | 100% |
| claude-web-rebuild-specifics | 7 | 21 | AI 7/7 | 100% |
| claude-web-blind-writer-alt | 7 | 21 | AI 7/7 | 100% |
| heldout-samples | 10 | 20 | AI 10/10 | 100% |
| heldout-rebuild | 10 | 20 | AI 10/10 | 100% |
| heldout-rebuild-specifics | 10 | 20 | AI 10/10 | 100% |
| ab-old | 12 | 24 | AI 12/12 | 100% |
| ab-new | 12 | 24 | AI 12/12 | 100% |
| ab-paste-old | 4 | 8 | AI 4/4 | 89% |

The one score under 100% is the control text `ab-paste-old/0-03`, which GPTZero called "uncertain" in both scans (AI 56% and 57%, mixed 44% and 43%). Some rebuilds carried the headline "Possible AI Paraphrasing" (the `ai_paraphrased` column).

The browser agent's sentence-level analysis (`ab/proposals/proposals.md`) read 1,037 highlighted sentences in 62 skill outputs: 20% dark amber, 56% light amber, 23% green. A tell listed in SKILL.md explained 58% of the dark-amber sentences; most of the rest were plain factual sentences related to nothing around them. None of the four candidate edits moved the dark-amber share by more than two runs of the same text already differ (9.9 points), so none was adopted.

### Local detector proxy (development only; it did not predict GPTZero) (desklib DeBERTa-v3-large classifier, P(AI); below 0.5 counts as human)

| Condition | Samples | Mean ai | Median | Human | Mixed | AI |
|---|---|---|---|---|---|---|
| samples | 7 | 0.99 | 1.00 | 0 | 0 | 7 |
| blader-humanizer | 7 | 0.73 | 0.93 | 1 | 0 | 6 |
| aiscientists-academic-humanizer | 7 | 0.84 | 0.99 | 2 | 0 | 5 |
| matsui-humanizer-academic | 7 | 0.64 | 0.64 | 3 | 0 | 4 |
| ours-polish | 7 | 0.67 | 0.74 | 3 | 0 | 4 |
| ours-rebuild | 7 | 0.21 | 0.04 | 6 | 0 | 1 |
| ours-rebuild-specifics | 7 | 0.17 | 0.01 | 6 | 0 | 1 |

| Sample | samples | blader-humanizer | aiscientists-academic-humanizer | matsui-humanizer-academic | ours-polish | ours-rebuild | ours-rebuild-specifics |
|---|---|---|---|---|---|---|---|
| 01-abstract-se | 1.00 A | 0.56 A | 0.48 H | 0.64 A | 0.46 H | 0.02 H | 0.01 H |
| 02-introduction-security | 0.96 A | 0.09 H | 0.44 H | 0.23 H | 0.03 H | 0.02 H | 0.01 H |
| 03-related-work-fuzzing | 1.00 A | 0.93 A | 1.00 A | 0.40 H | 0.99 A | 0.04 H | 0.01 H |
| 04-discussion-hci | 1.00 A | 0.99 A | 1.00 A | 0.97 A | 0.98 A | 0.22 H | 0.22 H |
| 05-grant-significance | 1.00 A | 0.53 A | 0.96 A | 0.22 H | 0.47 H | 0.01 H | 0.01 H |
| 06-fellowship-statement | 1.00 A | 0.98 A | 0.99 A | 1.00 A | 0.74 A | 0.14 H | 0.00 H |
| 07-abstract-biomed | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 1.00 A | 0.94 A |

A = judged AI (P >= 0.5), H = judged human. The second proxy, Binoculars with Qwen2.5-1.5B (lower is more AI-like; human abstracts scored about 1.01 on average), gave mean scores of 0.95 for the AI drafts, 0.93 to 0.96 for the three other humanizers and our polish mode, 1.00 for our rebuild, and 1.00 for rebuild with the author's answers.

### Tells and fidelity (`scripts/scan.py`)

| Condition | Tell index (mean) | Mean sentence length | Numbers kept | Citations kept | Shared 4-grams | Length ratio |
|---|---|---|---|---|---|---|
| samples | 76 | 20.8 | | | | |
| blader-humanizer | 15 | 20.4 | 23/23 | 10/10 | 0.42 | 0.88 |
| aiscientists-academic-humanizer | 18 | 18.1 | 23/23 | 10/10 | 0.45 | 0.93 |
| matsui-humanizer-academic | 26 | 20.4 | 23/23 | 10/10 | 0.33 | 0.83 |
| ours-polish | 0 | 20.9 | 23/23 | 10/10 | 0.44 | 0.82 |
| ours-rebuild | 3 | 19.5 | 23/23 | 10/10 | 0.10 | 0.69 |
| ours-rebuild-specifics | 2 | 22.0 | 23/23 | 10/10 | 0.04 | 1.06 |

In `ours-rebuild-specifics`, every number not in the original came from the author notes (`scan.py --notes`): zero unsourced numbers across the seven texts.

### What we learned

- GPTZero recognized every text an LLM wrote or rewrote. Editing in place, rebuilding from a claim ledger, the author's facts, a second Claude model as the writer, real use in claude.ai, and four candidate edits all left the verdict at AI. The matsuikentaro1 notes found that rebuilding moved a commercial detector's verdict; with Claude writers and GPTZero in December 2026, it did not.
- The local proxies misled us. The DeBERTa classifier judged six of seven rebuilds human and the pilot variants as low as 0.001; Binoculars agreed in direction. Neither says anything about GPTZero.
- GPTZero judged all 16 human-written abstracts human. They have been public since 2019 and 2020, so they may be in its training data; the test shows no false positive on these texts, not a false-positive rate.
- The skill kept every number and citation in every condition. In claude.ai, though, a clean rebuild of the fellowship statement added career details that were in neither the draft nor the notes, apparently from the account's memory (redacted copy in `outputs/claude-web-rebuild/06-fellowship-statement.md`). `scan.py --original` flagged its added numbers. Version 1.0.1 forbids facts from memory and also flags new names, which caught a second defect: the claude.ai blind writer printed ledger labels ("which answers P2").
- What the skill still changes is what a reader sees: the tell index falls from 76 to 0 to 3, and rebuild shares 4 to 10 percent of the draft's four-word sequences.

## Reproduce

```bash
python3 eval/scan_all.py                                   # tells and fidelity -> eval/results/scan.csv
python3 -m venv .venv-det && .venv-det/bin/pip install torch transformers safetensors sentencepiece protobuf
.venv-det/bin/python eval/local_detectors.py eval/samples eval/outputs/* --csv eval/results/local.csv
python3 eval/report.py eval/results/local.csv
```

GPTZero: follow "GPTZero protocol" in `AGENTS.md` (web app) or run `scripts/gptzero_check.py` with an API key, then `python3 eval/report.py --write eval/results/SUMMARY.md`.

## Caveats

- Seven samples are enough to show direction, not to estimate rates. Add samples, especially from your own field, before drawing conclusions.
- The local proxies are not GPTZero, and they disagreed with it: the DeBERTa classifier called six of seven rebuilds human, and GPTZero called all seven AI. On the 16 human abstracts it gave 13 a probability under 0.2 and one a false positive of 0.97.
- The author notes are fictional and were written by an AI, so "rebuild + author's answers" tests how the skill uses supplied facts, not text in a real author's own words.
- All rewrites were produced by one model family (Claude). Matsui's notes found that the writer's model family changes detector outcomes; a cross-family writer is worth testing.
- Detector versions change. Date every result.
