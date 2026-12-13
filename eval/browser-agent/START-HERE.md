# Start here: testing Write Like 2021 with a browser agent

You are a browser agent (Claude in Chrome, Antigravity, or another) helping test and improve Write Like 2021, a skill that proofreads and rewrites academic writing so it reads like the author wrote it, keeping every number, citation, and claim. Read this file fully before starting any task. Your tasks are in one of these files:

- `TASKS-CHROME.md`: Claude in Chrome, using claude.ai and GPTZero through the local kit server.
- `TASKS-AGY.md`: Antigravity (agy), a local agent that edits this repository and drives a browser: the own-writing test in the Gemini and ChatGPT web apps, scoring, and improvement proposals (no claude.ai).
- `TASKS.md`: agents given the test kit that only use GPTZero. When one of these tasks asks you to apply the skill, you are the skill's user, so read `SKILL.md` and follow it exactly as written.

## If you are reading this through the local kit server

If you opened this file at `http://127.0.0.1:8765`, the person is running the kit server on their computer. Read any kit file at `http://127.0.0.1:8765/file/<path>` (for example `/file/SKILL.md` or `/file/eval/samples/01-abstract-se.md`). Save every result yourself at `http://127.0.0.1:8765/submit`: GPTZero rows with the CSV form (13 columns, see below), and every text you produce with the text form, giving its path. The page answers OK or NOT SAVED with the reason; fix and resubmit until it says OK. `http://127.0.0.1:8765/results` shows the rows saved so far. You still finish each task with a short report in your reply.

## If you cannot open the kit server

Some agents run their browser on another computer, where `http://127.0.0.1:8765` does not exist (ChatGPT agent in the cloud, for example). Then read the kit from the attached files and return everything you would have saved as one Markdown file per task part, named for the part (for example `results-part-A.md`). Offer it for download. If you cannot create files, paste it in your reply inside a code block, split over several replies if it is long.

Put each file between a line `===== FILE: <path> =====` and a line `===== END FILE =====`. GPTZero rows go under the path `eval/results/gptzero.csv` (13 columns, see below; the header row is optional), and each text goes under the path the task gives:

```text
    ===== FILE: eval/results/gptzero.csv =====
    date,condition,sample,run,predicted_class,ai,mixed,human,ai_paraphrased,confidence,words,source,notes
    2026-12-13,own-draft,h01-cs-CR,1,human,0%,0%,100%,,highly confident,203,web,"The MAVLink is ... [green only]"
    ===== END FILE =====
    ===== FILE: eval/own-writing/outputs/own-proofread/h01-cs-CR.md =====
    (the corrected abstract alone)
    ===== END FILE =====
    ===== FILE: eval/own-writing/replies/own-proofread/h01-cs-CR.md =====
    (the whole reply, exactly as shown)
    ===== END FILE =====
```

The example is indented so that it cannot be mistaken for a real file boundary in a bundle; in your file, start each marker line at the beginning of the line. The person imports the file with `python3 eval/browser-agent/import_results.py <file>`, which applies the same rules as the kit server.

## What is in this kit

| Path | What it holds |
|---|---|
| `SKILL.md`, `references/` | The skill itself. Read `SKILL.md` before any task that applies or improves the skill. |
| `prompts/blind-writer.md` | The prompt for rebuild mode's blind writer (a writer that sees only a claim ledger, never the draft). |
| `prompts/chatgpt-instructions.md` | The condensed skill for chat apps. Not needed in these tasks. |
| `scripts/scan.py` | The skill's checker (Python 3, standard library). If you can run Python, use it for fidelity checks. |
| `eval/samples/` | Seven AI-drafted academic passages (the benchmark inputs). |
| `eval/author-notes/` | Fictional answers an author would give in interview mode, one per sample. |
| `eval/ledgers/` | Claim ledgers for rebuild mode: `NN-clean.md` (no author input), `NN-specifics.md` (with author notes). Ignore `NN-cuts.md`. |
| `eval/outputs/<condition>/` | Rewrites of each sample by three other humanizers and three modes of this skill. |
| `eval/human/` | Sixteen human-written arXiv abstracts from 2019 and 2020 (before ChatGPT), with sources in `SOURCES.md`. |
| `eval/own-writing/` | The own-writing test: the same sixteen abstracts with a few planted grammar errors (`drafts/`), its design (`README.md`), and the outputs and replies a task saves. |
| `eval/README.md` | How each condition was produced and the GPTZero results so far. |
| `eval/results/gptzero.csv` | The header row of the results file. |
| `TASKS.md` | The tasks, one per message from the person. |

All projects, tools, people, and numbers in the samples and notes are fictional. Never paste anything into GPTZero except texts from this kit or texts you write in a task.

## Rules

1. Work in a new tab. Do not change account settings, plans, or billing on any site, and do not delete existing documents or chats. The one setting a task may change is switching the Write Like 2021 skill on or off in claude.ai.
2. If a site asks you to log in or solve a CAPTCHA, or GPTZero shows a quota or payment message, stop and ask the person; they may take over the browser to log in. Never ask for or type a password.
3. Copy texts exactly. When you paste a file into GPTZero, paste the whole file and nothing else.
4. Never edit a text to lower a detector score during a measurement task. Measuring and improving are separate tasks.
5. Never suggest techniques that degrade text to fool detectors: typos, homoglyphs, invisible characters, odd spacing, rare synonyms, deliberate grammar errors.
6. Report what you see. If a result looks wrong or a step failed, say so; do not guess numbers.

## How to scan a text with GPTZero

1. Open https://app.gptzero.me in a new tab (already logged in).
2. Start a new document or scan, so the result is not mixed with a previous text.
3. Paste the full text and run the scan. Use Advanced Scan if it is offered (it gives sentence highlights and the "AI paraphrased" check).
4. Wait for the result, then record:
   - `predicted_class`: GPTZero's verdict, written as ai, mixed, or human.
   - `ai`, `mixed`, `human`: the three percentages, with the % sign (for example 97%).
   - `ai_paraphrased`: the "AI paraphrased" percentage if GPTZero shows one; otherwise leave blank.
   - `confidence`: GPTZero's wording (highly confident, moderately confident, uncertain).
   - `notes`: the first highlighted sentence (first 80 characters), in double quotes. Then GPTZero's headline and any tag in square brackets, such as [GPTZero headline: Possible AI Paraphrasing] or [tag: AI Polished]. Add any problem, such as "retried".
5. Scan every text twice, as separate scans (`run` 1 and `run` 2), unless the task says otherwise.

## How to return results

End each task with:

1. A CSV block, one row per scan, in exactly this format:

```csv
date,condition,sample,run,predicted_class,ai,mixed,human,ai_paraphrased,confidence,words,source,notes
2026-12-12,samples,01-abstract-se,1,ai,100%,0%,0%,,highly confident,221,web,"Large Language Models (LLMs) have emerged..."
```

   `condition` is the folder name (for example `samples`, `ours-rebuild`, `human`) or the new condition name the task gives. `sample` is the file name without `.md`. `words` is the word count of the text. `source` is `web`.

2. Every new text you produced (rewrites, new drafts, new notes), each in its own fenced block headed by its intended path, for example:

````
### eval/heldout/outputs/heldout-rebuild/01-ml-abstract.md
```text
...the full text...
```
````

3. A short report: what you did, anything that failed, and what you noticed (for example which kinds of sentences GPTZero highlighted).

If you can write files directly, also save the CSV rows to `eval/results/gptzero.csv` and the texts to their paths, but still include them in your report.
