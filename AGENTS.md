# Guide for agents and contributors

This file explains how to change Write Like 2021 without breaking the skill, and how to run the benchmark, including the GPTZero test.

## What this repo is

An agent skill written in Markdown. `SKILL.md` is the prompt agents read; everything else supports it. There is no build step.

| Path | Role |
|---|---|
| `SKILL.md` | The skill. Source of truth. Portable YAML front matter, 24 numbered tells (§1 to §24), eight modes (check, proofread, coach, model, polish, rebuild, voice, interview), procedures, and writing rules. |
| `references/` | Loaded on demand: `human-style.md` (pre-2020 section targets), `phrases.md` (corpus-checked Phrasebank frames and wording alternatives), `exemplars.tsv.gz` (100,040 strictly licensed CC0/CC BY/US-PD pre-2020 model sentences), `generic-frames.tsv.gz` (35,039 6-word frames appearing in >=3 corpus papers), plus vocabulary lists, proofreading patterns, section playbooks, proposals, rebuild details, voice profile template, detectors, and sources. |
| `prompts/blind-writer.md` | The prompt rebuild mode gives to a writer that never sees the draft (supports optional pre-2020 model sentences). |
| `prompts/chatgpt-instructions.md` | Condensed skill for chat apps (the paste block). It has no length cap: do not cut rules to make it shorter. |
| `scripts/scan.py` | Standard-library scanner: tells, usage slips, sentence/rhythm S/M/L and flat-run stats, clause/syntax stats, tell index, fidelity, words changed, overlap checks, and voice statistics. |
| `scripts/exemplars.py` | Standard-library search over `references/exemplars.tsv.gz`: reference sentences by section, function, length, and field; `--template` (slots for model mode); `--words` (plainer word choices with real examples, from `references/word-choices.tsv`); `--paragraph` (move-sequence search); `--check` (Rule 7 anti-copying check against `references/generic-frames.tsv.gz`). |
| `scripts/online_refs.py` | Standard-library client for `exemplars.py --online`: abstracts of papers published before the cutoff (default 2022) from Crossref and Europe PMC, plus arXiv, OpenAlex (`OPENALEX_API_KEY`), and Semantic Scholar (`S2_API_KEY`) when they answer. It sends only the words `exemplars.py` picks (at most eight topic words found in the bank), never numbers or sentences, and caches results for a day. |
| `scripts/template_check.py` | Standard-library checker for model mode: per sentence, the share of words taken from the pre-2020 template, any non-generic model word kept, words added outside the slots, and Rule 7; for the whole text, numbers and citations kept against the draft. |
| `references/word-choices.tsv` | AI-favored words and phrases with plainer choices, evidence, and notes, read by `scripts/exemplars.py --words`. Every choice must be a common word in the bank (check its rate), never a rare synonym chosen to look human. |
| `scripts/gptzero_check.py` | Optional GPTZero API client (needs `GPTZERO_API_KEY`). |
| `scripts/validate.py` | Package consistency checks. Run before every commit. |
| `scripts/build_dist.py` | Builds `dist/write-like-2021-skill.zip` (upload to Claude) and `dist/write-like-2021-test-kit.zip` (for a browser agent). Attach the skill zip to each GitHub release. |
| `eval/browser-agent/` | Browser-agent testing. `START-HERE.md` (rules, GPTZero procedure, result format); `TASKS.md` (GPTZero-only tasks for an agent given the test kit); `TASKS-CHROME.md` (tasks for Claude in Chrome, using claude.ai and the kit server); `TASKS-AGY.md` (the own-writing test, scoring, and A/B-tested proposals for Antigravity, a local agent with a browser); `kit_server.py` (local bridge on 127.0.0.1:8765 that serves the kit and saves results into `eval/`); `import_results.py` (imports a results file from an agent that cannot reach the kit server, with the server's rules). |
| `eval/` | Benchmark: samples, fictional author notes, ledgers, outputs per condition, human-written controls (`eval/human/`), the own-writing test (`eval/own-writing/`), results, report scripts, local detector proxies. `eval/private/` and `eval/own-writing/incoming/` (browser-agent scratch, which can hold page snapshots with account details) are gitignored and never served or packaged. |
| `research/` | How the sentence bank was built: `FINDINGS.md` (what separates 2010 to 2019 human papers from matched AI text, with numbers), `corpus/build_corpus.py` (collects the corpus; its cache is gitignored), `build_bank.py` (builds `references/exemplars.tsv.gz`, keeping only CC0, CC BY, and public-domain sentences with per-sentence attribution), `build_generic_words.py`, and `analyze.py`. |
| `assets/` | README banner in the claude.ai palette: `banner.svg` (light) and `banner-dark.svg` (dark, shown through `<picture>`). Keep version-specific numbers out of them, and keep the two files in step. `chatgpt-release.png` is a screenshot of OpenAI's archived ChatGPT announcement (November 30, 2022; © OpenAI) that the READMEs show to explain the name. |
| `.claude-plugin/`, `.cursor-plugin/`, `agents/openai.yaml`, `package.json` | Packaging for Claude Code, Cursor, Codex, and pi. |

## Rules for changes

- Keep `SKILL.md`, `prompts/chatgpt-instructions.md`, and `README.md` in agreement. A behavior change in the skill usually needs the same change in the ChatGPT block.
- Patterns are numbered §1 to §N without gaps, strongest first. Prefer folding a new tell into an existing pattern. If the count changes, update "N tells" in both READMEs.
- Keep the word lists in `scripts/scan.py` (TIER1, TIER2, PHRASES) in sync with `references/vocabulary.md`, and describe every usage pattern (USAGE) in `references/proofread.md`; the validator checks the second.
- Version: the same version in `SKILL.md` (`metadata.version`), the first `CHANGELOG.md` heading, `.claude-plugin/plugin.json`, and `.cursor-plugin/plugin.json`. The plugin descriptions equal the first sentence of the `SKILL.md` description.
- Length: `SKILL.md` has no word cap. Every word of it is read on each use, so long reference material can go in `references/`.
- Style of the instructions themselves: no em dashes, little bold, sentence-case headings, plain words. Models copy the style of their prompt, so the skill must not contain the tells it removes, except inside watch lists and examples.
- Examples must not model invention: an "After" contains only facts from its "Before", or `[[ADD]]` placeholders.
- Never add a technique that degrades text to fool detectors: typos, homoglyphs, invisible characters, odd spacing, rare synonyms, deliberate grammar errors. Pull requests that add these will be closed.
- Online search: scripts make network calls only with `--online`, use only the standard library, and send only topic words that occur in the bank. Web reference sentences must come from papers published before the cutoff and be quoted word for word from the opened page with link and year, never from memory.
- Run `python3 scripts/validate.py` before committing. Before a release also run `npx skills add . --list` and `claude plugin validate .`.

## The benchmark

`eval/samples/` holds seven AI-drafted passages (abstract, introduction, related work, discussion, grant significance, fellowship statement, biomedical abstract). All projects, tools, and numbers in them, and in `eval/author-notes/`, are fictional.

Conditions, each a folder in `eval/outputs/`:

| Condition | How it is made |
|---|---|
| `samples` | The originals (scored from `eval/samples/`). |
| `blader-humanizer` | blader/humanizer v4 applied by a fresh agent, embedded mode. |
| `aiscientists-academic-humanizer` | AIScientists-Dev/academic-humanizer v0.3.3 applied by a fresh agent. |
| `matsui-humanizer-academic` | matsuikentaro1/humanizer_academic v3.1 applied by a fresh agent (its own choice of rebuild or edit). |
| `ours-polish` | This skill, polish mode, clean output. |
| `ours-rebuild` | This skill, rebuild mode: ledgers in `eval/ledgers/NN-clean.md`, written by a fresh agent that saw only the ledger and `prompts/blind-writer.md`. |
| `ours-rebuild-specifics` | Same, with the fictional author answers from `eval/author-notes/` (`eval/ledgers/NN-specifics.md`). |

Each output file contains only the rewritten passage.

### GPTZero protocol (browser)

For an agent with browser control (for example Codex) or a person. Use the GPTZero web app at https://app.gptzero.me with the account owner's permission.

1. Open a new tab at https://app.gptzero.me. Do not change account settings.
2. For each file in `eval/samples/` and in each folder of `eval/outputs/`: paste the full text of the file into the input box, run the scan (Advanced Scan if available), and wait for the result.
3. Record one row per scan in `eval/results/gptzero.csv` with these columns: `date,condition,sample,run,predicted_class,ai,mixed,human,ai_paraphrased,confidence,words,source,notes`. Use the folder name as `condition` (`samples` for the originals) and the file name without `.md` as `sample`. Write probabilities as percentages with the % sign (for example 97%, 0%, 1%). Put "web" in `source`. In `notes`, copy the first highlighted sentence, if any, in double quotes.
4. Scan every file twice (`run` 1 and 2). If GPTZero shows "AI paraphrased", record its probability in `ai_paraphrased`.
5. Summarize: `python3 eval/report.py --write eval/results/SUMMARY.md`.
6. Do not edit outputs to chase a score during a measurement run. Measurement and tuning are separate steps.

With an API key instead: `export GPTZERO_API_KEY=...` then `python3 scripts/gptzero_check.py eval/samples/*.md eval/outputs/*/*.md --run 1`.

### Improving the skill from results

1. Read the highlighted sentences in GPTZero for the conditions that failed. Classify each by tell (§ number) or as "no tell found".
2. Change `SKILL.md` (and the ChatGPT block) to address the pattern, not the sentence.
3. Regenerate the `ours-*` outputs with fresh agents, exactly as the table above describes. Never edit outputs by hand.
4. Re-score. Report the before and after numbers in `CHANGELOG.md`.
5. Guard against overfitting: before tuning, write new samples into `eval/heldout/` that the tuning never sees, and report held-out results separately. Results on one detector version can change when the detector updates; date every result.

### Own-writing test

`eval/own-writing/` tests correction on human-written text. The drafts are the 16 abstracts of `eval/human/` with 76 planted grammar errors (`make_drafts.py`, seeded; `answer-key.json`). Two routes run it, and both scan every text on GPTZero. Task 6 in `eval/browser-agent/TASKS-CHROME.md` corrects the drafts in claude.ai: proofread mode, then plain "polish" and "fix the grammar". `eval/browser-agent/TASKS-AGY.md` does the same from Antigravity in the Gemini and ChatGPT web apps, with the skill's chat-app block and no claude.ai, and ends with proposals that must be reviewed before anything in the skill changes. Saved replies become outputs with `eval/own-writing/extract.py`. When a web app blocks automation, `eval/own-writing/run_api.py` sends the same messages through an API into `-api` conditions. Score with `python3 eval/own-writing/score.py` (`--samples h01-h08` for one half), which writes `eval/results/OWN-WRITING.md`. Do not regenerate the drafts or the answer key once a run has started. Never add an example from these abstracts to the skill: that would leak the test into the instructions.

### Local proxies

`eval/local_detectors.py` scores files with two free detectors (a DeBERTa classifier and Binoculars). They are fast and free, and they do not predict GPTZero: in December 2026 the DeBERTa classifier called six of seven rebuilds human, and GPTZero called all seven AI. Never report a proxy score as evidence about any detector. Only GPTZero results go in the README.

## Writing style for docs and prompts

Lead with the point, use common words and active voice, keep sentences short, use one term for one thing, and keep exact identifiers, commands, and paths. Use `must` for requirements.

Keep `README.md` and `README.zh-CN.md` general, so they stay true as the project grows. The name is the goal (write the way papers read before AI writing tools), not a date range: describe the bank as papers published before AI writing tools, and mark details of the current bank with "this version" (this version's bank uses papers published before 2020, and web references may come from papers published before 2022). Exact counts, such as the bank size and the number of word choices or frames, belong in `CHANGELOG.md`, not in the READMEs or the banner. Test results in a README must name the version they are for. The tell count is the one exception, because `scripts/validate.py` checks it. The two READMEs must say the same thing.
