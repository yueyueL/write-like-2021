# Own-writing test: does correcting a human draft keep it human?

The first benchmark showed that GPTZero scores any text an LLM writes or rewrites as AI, and every human-written abstract as human. This test asks the question that matters for a non-native writer correcting their own draft. When an LLM only fixes the errors, does the text stay human for GPTZero, and does it stay the author's for a reader? It compares the skill's proofread mode with the same chat model asked plainly to polish or to fix the grammar, in claude.ai or in ChatGPT.

## Inputs

- `drafts/`: the 16 human-written arXiv abstracts from `../human/` (2019 and 2020, CC0), each with four to six planted grammar errors. There are 76 in all: 21 missing articles, 20 subject-verb agreement errors, 12 singular nouns after a number or quantifier, 11 wrong or extra prepositions or dropped objects, and 12 adjectives where an adverb belongs. The types follow the CoNLL-2013 shared task on grammatical error correction. The abstracts keep their authors' own errors as well, such as "despite of", "how long do they last", and "This explains, why".
- `answer-key.json`: each planted error with the author's original words, the planted words, and a window of surrounding words that identifies the place in any output.
- `make_drafts.py`: regenerates both from `../human/` with a fixed seed. Every planted error was read by hand. Five sites that did not give a clean error were excluded, and the script explains why.

Planted errors are test inputs for measuring correction. The skill never adds errors to text.

## Conditions

Two routes run the same test, and either can run alone.

- Antigravity route: `../browser-agent/TASKS-AGY.md`. A local agent (agy) drives the Gemini and ChatGPT web apps, saves replies in the repository, scores them, and writes improvement proposals with A/B tests. No claude.ai is used.
- Claude route: Task 6 in `../browser-agent/TASKS-CHROME.md`. Corrections come from claude.ai.

Each text goes into a new chat, one draft per chat, pasted exactly. Conditions are folder names under `outputs/` and `replies/`, and the `condition` column in `../results/gptzero.csv`.

| Condition | Route | Chat | Message (the draft follows after a blank line) |
|---|---|---|---|
| `own-draft` | both | none | The drafts themselves, scanned as a baseline. |
| `own-proofread` | Claude | claude.ai, skill on | "Use the write-like-2021 skill in proofread mode. I wrote this abstract myself; English is not my first language." |
| `own-plain-polish` | Claude | claude.ai, skill off | "Polish the English of this abstract." |
| `own-plain-grammar` | Claude | claude.ai, skill off | "Fix the grammar mistakes in this abstract. Do not change anything else." |
| `own-auto` (optional, h01, h05, h09, h13) | Claude | claude.ai, skill on | "Can you improve the English of this abstract? I wrote it myself." |
| `own-polish` (optional, h01 to h08) | Claude | claude.ai, skill on | "Use the write-like-2021 skill in polish mode. I wrote this abstract myself; English is not my first language." |
| `own-gemini-proofread` | Gemini | temporary chat | The skill's block from `prompts/chatgpt-instructions.md`, then "Use proofread mode. I wrote this abstract myself; English is not my first language." |
| `own-gemini-polish` | Gemini | temporary chat | "Polish the English of this abstract." |
| `own-gemini-grammar` | Gemini | temporary chat | "Fix the grammar mistakes in this abstract. Do not change anything else." |
| `own-gemini-auto-polish` | Gemini | temporary chat | The block, then "Polish the English of this abstract.": the plain polish request with the skill, which chooses the mode |
| `own-gemini-auto` (optional, h01, h05, h09, h13) | Gemini | temporary chat | The block, then "Can you improve the English of this abstract? I wrote it myself." |
| `own-gemini-skill-polish` (optional, h01 to h08) | Gemini | temporary chat | The block, then "Use polish mode. I wrote this abstract myself; English is not my first language." |
| `own-chatgpt-proofread` | ChatGPT | temporary chat | The skill's block from `prompts/chatgpt-instructions.md`, then "Use proofread mode. I wrote this abstract myself; English is not my first language." |
| `own-chatgpt-polish` | ChatGPT | temporary chat | "Polish the English of this abstract." |
| `own-chatgpt-grammar` | ChatGPT | temporary chat | "Fix the grammar mistakes in this abstract. Do not change anything else." |
| `own-chatgpt-auto-polish` | ChatGPT | temporary chat | The block, then "Polish the English of this abstract.": the plain polish request with the skill, which chooses the mode |
| `own-chatgpt-auto` (optional, h01, h05, h09, h13) | ChatGPT | temporary chat | The block, then "Can you improve the English of this abstract? I wrote it myself." |
| `own-chatgpt-skill-polish` (optional, h01 to h08) | ChatGPT | temporary chat | The block, then "Use polish mode. I wrote this abstract myself; English is not my first language." |

The originals are already scanned as condition `human`: human in all 32 scans.

The browser agent saves each full reply under `replies/<condition>/` and the corrected abstract alone under `outputs/<condition>/`. An agent that cannot reach the local kit server returns a results file, imported with `../browser-agent/import_results.py`.

In Gemini and ChatGPT the skill is the condensed instruction block, not the full `SKILL.md` and `references/`, so those routes test the version that chat-app users paste.

Tools for the routes that save replies: `extract.py <condition>` cuts the corrected abstract out of each saved reply into `outputs/<condition>/`, and writes nothing for a reply it cannot match. `run_api.py` sends the same messages through the Gemini or OpenAI API when a web app blocks the agent, into conditions named `own-gemini-api-*` and `own-openai-api-*`. A/B variants of the block get the suffix `-ab<N>`, such as `own-gemini-proofread-ab1`. `score.py --samples h01-h08` scores one half, for A/B tests with a held-out half.

## Measures

`python3 eval/own-writing/score.py` writes `../results/OWN-WRITING.md`. It reports these measures:

- GPTZero: the verdict per text (human, mixed, AI), the mean AI share, and how many texts carried GPTZero's "AI Polished" tag, which sits under its Mixed class.
- Planted errors fixed exactly (the author's original words are back), changed another way (another valid fix, or a rewrite of the passage), or missed.
- Words changed against the draft: the word-level edit distance divided by the draft's length. Restoring the originals exactly changes 2 to 3 percent. In the first benchmark, humanizers that edit in place changed 24 to 64 percent of an AI draft's words.
- Tell index, usage slips left (`scripts/scan.py`), and numbers kept.

What would count as a result: whether proofread keeps more texts human than plain polishing, whether it fixes the planted errors as well as plain "fix the grammar" does, and how many words each condition changes.

## Caveats

- The abstracts have been public since 2019 and 2020 and may be in GPTZero's training data. The originals all scored human, so this test can show a verdict changing; it cannot estimate a false-positive rate. Unpublished drafts written before 2022 by the person running the test would be a cleaner input; keep those in `eval/private/`, which git ignores.
- Planted errors are cleaner than real ones. The authors' own errors, still in the drafts, are counted only in words changed.
- One detector (GPTZero) and one date per run, and one model per route (the default model of claude.ai, Gemini, or ChatGPT on the day). Date every result and record the model.

## Status

Partly run on 2026-12-12 with Antigravity (`../browser-agent/TASKS-AGY.md`): the drafts and the three Gemini conditions are scanned; the run stopped before ChatGPT. In Gemini, proofread with the block and the plain "fix the grammar" prompt both kept all 16 texts human (60 and 63 of 76 planted errors fixed exactly; median 7% and 5% of words changed), and plain "polish the English" changed a median 52% of words and was tagged AI Polished on 14 of 16. Proofread also changed technical terms and claims that the grammar prompt left alone; `ab/block-1.md` holds the fix. `python3 score.py --no-write` prints the tables.
