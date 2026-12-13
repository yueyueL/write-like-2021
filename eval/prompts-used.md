# Prompts used to produce the benchmark outputs

Every output in `eval/outputs/` was produced by a fresh agent (Claude Opus 5.5 in Claude Code) that received one of the prompts below and nothing else. Paths are relative to the repository root; the competitor skills were cloned from GitHub on 2026-12-11 (blader/humanizer v4.0.0, AIScientists-Dev/academic-humanizer v0.3.3, matsuikentaro1/humanizer_academic v3.1.0). To regenerate a condition, give a new agent the same prompt.

## Shared context

All prompts told the agent:

- The samples are sections of papers, a grant proposal, and a fellowship application that the author drafted with ChatGPT. The author wants them to read as if a person wrote them, without changing their facts. No writing sample is available and the author cannot answer questions.
- Treat each sample as an independent job.
- If the skill would ask a question or insert a placeholder, do not; leave the missing information out. The final text must be clean prose that could be pasted into an AI detector.
- Write only the final passage to `eval/outputs/<condition>/<sample filename>`: no title, no notes, plain text, blank lines between paragraphs.
- Do not read other files in the repository, do not run an AI detector, and do not call external services or other model CLIs.

## blader-humanizer

"Apply ONE skill, exactly as written: blader/humanizer v4 SKILL.md. Read the whole file first and follow it faithfully. Use the skill's Embedded mode: produce only the final text."

## aiscientists-academic-humanizer

"Apply ONE skill, exactly as written: AIScientists-Dev/academic-humanizer v0.3.3 SKILL.md, with its examples file examples/before-after.md. Samples 05 and 06 are funding-application text; the others are paper sections. Write only the cleaned text, not the change report."

## matsui-humanizer-academic

"Apply ONE skill, exactly as written: matsuikentaro1/humanizer_academic v3.1. Read SKILL.md, references/reader-clarity.md, and references/rebuild-mode.md, and follow the skill faithfully, including its choice between rebuild mode and editing in place. Every sample was drafted by an LLM. Where rebuild mode asks for a writer from another model family or a subagent, neither is available: use its third option (write from the ledger yourself without looking back at the input)."

## ours-polish

"Apply the skill in SKILL.md (and references/ as relevant) in polish mode. What the user asked: 'Polish this section (polish mode). I drafted it with ChatGPT. Give me clean text: no placeholders, no questions.' Under the skill's rule 3, clean text means leaving a missing fact out rather than writing a placeholder. You may run scripts/scan.py with --original."

## ours-rebuild and ours-rebuild-specifics, steps 1 to 4 (one agent)

"Run steps 1 to 4 of the skill's rebuild mode (SKILL.md, references/rebuild.md, prompts/blind-writer.md) on each sample and produce two ledgers in eval/ledgers/: NN-clean.md (no author answers, no [[ADD]] markers) and NN-specifics.md (the author's interview answers are in eval/author-notes/NN; attach them in step 4, copying numbers and names exactly, adding nothing that is in neither the sample nor the notes). Ledger lines use your own keywords, not the sample's phrases. Length budget: clean, the post-cut word count (max 1.05x); specifics, the original word count (max 1.1x). Record cuts in NN-cuts.md. Write no prose."

## ours-rebuild and ours-rebuild-specifics, step 5 (one fresh agent per condition)

"You are a blind writer. Read only prompts/blind-writer.md and the ledger files eval/ledgers/NN-clean.md (or NN-specifics.md). For each ledger, fill the prompt's blocks from the ledger's header and follow it. Do not read any other file."

## Step 6

Verification ran `scripts/scan.py <output> --original <sample>` on each output. Fidelity results are in `eval/README.md`.

## Author notes

`eval/author-notes/` simulates the answers an author gives in interview mode. All tools, people, and numbers in them are fictional.

## Browser-agent conditions (claude.ai)

The claude-web, heldout, ab, and own-writing conditions were produced in claude.ai by Claude in Chrome. Their exact messages are in `browser-agent/TASKS-CHROME.md` (Tasks 3 to 6). The own-writing messages are also listed in `own-writing/README.md`.
