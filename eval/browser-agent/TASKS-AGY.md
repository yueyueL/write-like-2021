# Tasks for Antigravity (agy): test, evaluate, and improve proofread mode

Status: stopped on 2026-12-12 after Part B (the three Gemini conditions). The next work is `research/AGY-PLAN.md`.

Antigravity runs on this computer. Its agent reads and writes this repository, runs Python, and controls a browser. This file uses it to run the own-writing test in the Gemini and ChatGPT web apps, score the results, and propose improvements. It uses no claude.ai. Design and measures: `eval/own-writing/README.md`. Rules for every agent in this repository: `AGENTS.md`.

## Setup (the person, once)

1. Open the repository in Antigravity, for example `agy .` from the repository folder. Allow the agent to use the terminal, edit files in this folder, and use the browser. Antigravity may ask you to set up its browser the first time.
2. In the agent's browser, log in to https://app.gptzero.me, https://gemini.google.com, and https://chatgpt.com. If Google or OpenAI refuses to sign in inside the agent's browser, see "API fallback" below.
3. For the test, turn off ChatGPT custom instructions, and Gemini personal context and saved info, if you use them. Temporary chats skip memory but may still follow custom instructions.
4. Paste the kickoff prompt. Then paste Parts A, B, C, C2, D, and E one at a time, each after the previous one has finished. Part F is optional. If the agent stops in the middle of a part, paste "Continue".

Budget: 96 web chats for Parts B and C (48 in Gemini, 48 in ChatGPT), 32 for Part C2 (16 in each), up to 48 Gemini chats for the A/B tests in Part E, and 24 more for the optional Part F. GPTZero: about 25,000 words for Parts A to C, about 6,500 for Part C2, plus up to 10,000 for Part E. No claude.ai chats.

## Rules for the agent

1. Read `AGENTS.md` and follow it. This is a measurement: never try to change a detector score, never edit a text by hand, and never write a correction yourself. Every corrected text comes from its own chat in a web app (or, in the API fallback, from its own API request).
2. Write only these: `eval/own-writing/replies/<condition>/`, `eval/own-writing/outputs/<condition>/` (through `extract.py`), `eval/own-writing/incoming/` (scratch: ignored by git and never packaged or served; page snapshots there can show the account name and email, so copy nothing from them into any other file), `eval/own-writing/ab/`, `eval/own-writing/analysis.md`, `eval/own-writing/proposals.md`, and GPTZero rows through `python3 eval/browser-agent/import_results.py`. Never edit `SKILL.md`, `prompts/`, `references/`, `scripts/`, the READMEs, the drafts, the answer key, or `eval/results/gptzero.csv` directly. Do not commit or push.
3. Chats: one draft per chat, always a NEW temporary chat (if a site has none, a new normal chat, and say so), the message pasted exactly, and the default model. Write the model name the site shows in the notes of the first GPTZero row of each condition. Paste nothing into a chat except the block, the request line, and a draft from `eval/own-writing/drafts/`.
4. "The block" is the text inside the ```text fence of `prompts/chatgpt-instructions.md`, copied exactly (in Part E, of an A/B copy in `eval/own-writing/ab/`).
5. Replies: save each whole reply, exactly as shown (the site's copy button gives Markdown), as `eval/own-writing/replies/<condition>/<draft file name>`. After each condition, run `python3 eval/own-writing/extract.py <condition>`, which writes the corrected abstracts to `outputs/<condition>/`. For a line marked CHECK, read that reply and follow what `extract.py --help` says.
6. GPTZero: follow "How to scan a text with GPTZero" in `eval/browser-agent/START-HERE.md`. Scan each text once (run 1), and rescan once (run 2) any text that is mixed or not "highly confident". Put rows in `eval/own-writing/incoming/rows.csv` (13 columns with the header row), import them with `python3 eval/browser-agent/import_results.py eval/own-writing/incoming/rows.csv`, then delete that file. Import after every few scans, so an interruption loses little.
7. Stop and ask the person at any login, CAPTCHA, payment prompt, or usage-limit warning. Never type a password.
8. End every part with a short report: what you did, counts, anything that failed or looked wrong.

## Kickoff prompt

```text
You are working in the Write Like 2021 repository. Read AGENTS.md, eval/own-writing/README.md,
eval/browser-agent/TASKS-AGY.md, and the section "How to scan a text with GPTZero" in
eval/browser-agent/START-HERE.md. Follow the rules in TASKS-AGY.md for this whole session. Then do Part 0 of
TASKS-AGY.md, report, and wait for my next message.
```

## Part 0: check (no scans, no chats)

```text
Part 0. Run python3 --version and python3 eval/own-writing/score.py --no-write (it should print a table of
drafts). In your browser, check without sending anything: whether app.gptzero.me is logged in (and its plan and
remaining words); whether gemini.google.com and chatgpt.com are logged in, whether you can type into each, which
model each uses by default, and whether each offers a temporary chat. Report, and wait.
```

## Part A: GPTZero on the drafts (16 scans)

```text
Part A. Scan each of the 16 drafts in eval/own-writing/drafts/ on GPTZero once, as condition own-draft, sample =
the file name without .md, and import the rows as the rules say. Report how many GPTZero called human, mixed, and AI.
```

## Part B: Gemini web (48 chats, 48 scans)

```text
Part B. In gemini.google.com, for each of the 16 drafts, one NEW temporary chat per text:
  own-gemini-proofread: the block, a blank line, then this line, a blank line, and the draft:
      Use proofread mode. I wrote this abstract myself; English is not my first language.
  own-gemini-polish:   "Polish the English of this abstract." a blank line, and the draft (no block).
  own-gemini-grammar:  "Fix the grammar mistakes in this abstract. Do not change anything else." a blank
                       line, and the draft (no block).
Do the conditions in this order. For each condition: save the replies, run extract.py, scan every output on
GPTZero, and import the rows, before you start the next condition. Report as the rules say, with the verdict
counts per condition and any AI Polished tag or paraphrasing headline.
```

## Part C: ChatGPT web (48 chats, 48 scans)

```text
Part C. The same as Part B, in chatgpt.com temporary chats, with the conditions own-chatgpt-proofread,
own-chatgpt-polish, and own-chatgpt-grammar.
```

## Part C2: the same polish request, with the skill (32 chats, 32 scans)

Part B showed plain "Polish the English of this abstract." rewriting about half the words, with most texts tagged AI Polished. This part sends that same request with the block in front, so the skill chooses the mode. It measures what a user of the skill gets when they ask for polish.

```text
Part C2. For each of the 16 drafts, one NEW temporary chat per text, first in gemini.google.com (condition
own-gemini-auto-polish), then in chatgpt.com (condition own-chatgpt-auto-polish): the block, a blank line, then
this line, a blank line, and the draft:
    Polish the English of this abstract.
Save, extract, scan, and import as in Part B. Report the verdict counts and any AI Polished tag per condition,
and the mode each reply says it used (proofread, polish, another, or none stated).
```

## Part D: score and analyze (no chats)

```text
Part D. Run python3 eval/own-writing/score.py (it writes eval/results/OWN-WRITING.md) and
python3 eval/report.py --write eval/results/SUMMARY.md. Then write eval/own-writing/analysis.md for the person.
Include: the main table; what GPTZero did per condition (verdicts, AI Polished tags); how many planted errors
each condition fixed and how many words it changed; three examples of changes beyond the errors in each plain
"polish" condition (quote the draft and the output); every planted error that a proofread condition missed;
every change in a proofread or auto-polish reply that alters a technical term, the strength of a claim, or what
a sentence says (quote old and new); the mode each auto-polish reply used; anything in the proofread replies that
broke the format (no change list, more than three suggestions, questions). Keep it factual; mark your own
judgments as such.
```

## Part E: improve proofread mode (proposals and A/B tests)

```text
Part E. Read SKILL.md (the Proofread section), references/proofread.md, the proofread line of the block in
prompts/chatgpt-instructions.md, eval/own-writing/analysis.md, and the proofread replies with the most missed
errors or the most words changed.
Problem 1 is given (Claude Code's review of Part B): proofread changed technical terms and claims, which it must
leave to the author. In own-gemini-proofread: h04 "branch target predictor" to "branch direction predictor"; h08
"negative likelihood" to "negative log-likelihood", and "significant outperforms" to "outperforms" (the planted
error fixed by deleting the claim word); h06 "significantly more accurate" to "much more accurate"; h03 "relates
to the browser Tor" to "connects to the Tor network"; h11 "services provided by the Revenue" to "services by the
Revenue"; h16 "the impact it cause" to "the impact it can cause". The plain grammar condition made none of these.
Its A/B copy is ready: eval/own-writing/ab/block-1.md (two edits: rule 2 and the proofread line). Add the same
kind of examples from own-chatgpt-proofread if there are any. Its measure: in each change list, count the changes
to a technical term or a claim, and quote them.
1. Name at most two more problems in the proofread conditions (for example a type of planted error it often
   misses, a kind of change it makes that is not a fix, or a broken reply format). Give at least two quoted
   examples each.
2. For each problem, write the exact edit: old text -> new text, for the block and for the matching text in
   SKILL.md or references/proofread.md. Say why it helps a reader. No tricks, nothing that drops a fact, nothing
   that works by deleting content.
3. A/B test each edit on its own, block-1.md first: copy prompts/chatgpt-instructions.md to
   eval/own-writing/ab/block-<n>.md with only that edit (block-1.md exists already), run the proofread message
   with that block on drafts h01 to h08 in new Gemini temporary chats (condition own-gemini-proofread-ab<n>),
   extract, scan, and import. Compare with own-gemini-proofread on the
   same drafts: python3 eval/own-writing/score.py --samples h01-h08 --no-write. If the edit fixes more planted
   errors, changes fewer words, or (for Problem 1) changes fewer terms and claims, and is worse on nothing
   (GPTZero verdicts included), run it on h09 to h16 too and compare there: those drafts are the held-out check.
   Replies vary from chat to chat, so treat a difference of one or two errors as noise.
4. Write eval/own-writing/proposals.md: for each edit, the problem, the examples, the exact edit, the A/B numbers
   on both halves, and a recommendation: keep, drop, or needs more testing. Do not edit SKILL.md, the block, or
   any reference file yourself; Claude Code will review proposals.md and apply what holds up.
Report a summary.
```

## Part F (optional): the mode the skill chooses, and polish mode (24 chats)

```text
Part F. In new temporary chats, each message starting with the block, a blank line, the line below, a blank line,
and the draft:
  own-gemini-auto and own-chatgpt-auto, drafts h01, h05, h09, h13:
      Can you improve the English of this abstract? I wrote it myself.
  own-gemini-skill-polish and own-chatgpt-skill-polish, drafts h01 to h08:
      Use polish mode. I wrote this abstract myself; English is not my first language.
Save, extract, scan, and import as before. For the auto conditions, report which mode each reply says it used.
Then run python3 eval/own-writing/score.py again.
```

## Continue

```text
Continue the part you were working on. Check which replies and outputs exist under eval/own-writing/ and which
GPTZero rows are saved (python3 eval/report.py), then carry on with the first text that is not done, following
the rules in TASKS-AGY.md. Do not redo or overwrite finished texts.
```

## API fallback (only if a web app cannot be used)

If a site will not let the agent's browser sign in or type, and the person has set `GEMINI_API_KEY` or `OPENAI_API_KEY` in the agent's terminal (never in a file or a chat), the same messages can go through the API:

```bash
python3 eval/own-writing/run_api.py --provider gemini --list-models
python3 eval/own-writing/run_api.py --provider gemini --model MODEL_ID --condition proofread
python3 eval/own-writing/run_api.py --provider gemini --model MODEL_ID --condition polish
python3 eval/own-writing/run_api.py --provider gemini --model MODEL_ID --condition grammar
```

The results go to their own conditions (`own-gemini-api-*`, `own-openai-api-*`), are scanned on GPTZero like the rest, and are reported apart from web results: an API call has no chat app's system prompt. `--block eval/own-writing/ab/block-<n>.md --name own-gemini-api-proofread-ab<n>` runs an A/B variant.
