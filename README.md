<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner.svg" alt="Write Like 2021: academic English written from real papers published before AI writing tools." width="860">
</picture>

[![license](https://img.shields.io/badge/license-MIT-c15f3c?style=flat-square&labelColor=3d3d3a)](LICENSE)
![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FyueyueL%2Fwrite-like-2021%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&style=flat-square&color=c15f3c&labelColor=3d3d3a)
![reference sentences](https://img.shields.io/badge/reference_sentences-pre--2022_papers-c15f3c?style=flat-square&labelColor=3d3d3a)
![works with](https://img.shields.io/badge/works_with-Claude_·_Codex_·_Cursor_·_ChatGPT_·_Gemini-e8e6dc?style=flat-square&labelColor=3d3d3a)

**English** · [简体中文](README.zh-CN.md)

</div>

AI drafts sound alike because they reach for the same few sentence shapes. Papers written before AI writing tools don't sound like that: nobody was writing with a chatbot yet.

Write Like 2021 is an agent skill for academic writing that leans on those papers. Before it rewrites a sentence, it looks up three to five real sentences that do the same job in papers published before AI writing tools, in its own sentence bank and on the web, and it writes from them. Then it shows you those sentences and plainer choices for the words AI overuses, each in a real example, so you can write the final version in your own words. Every number, citation, and claim stays as you wrote it, and nothing is invented.

## What you get back

Give it a sentence an AI drafted:

> In this paper, we leverage a novel framework to comprehensively evaluate the security of 1,200 open-source Android apps.

It comes back with a plainer sentence and the material behind it:

> **Rewrite:** We evaluate the security of 1,200 open-source Android apps.
>
> **Reference sentences**
> 1. "In this paper, we evaluate the security guarantees of INS-aided GPS tracking and navigation for road transportation systems." *IEEE S&P 2019, arXiv:1808.03515, CC0*
> 2. "This paper proposes MDroid+, a framework for effective mutation testing of Android apps." *ESEC/FSE 2017, arXiv:1707.09038, CC0*
> 3. "In this paper, we present Deemon, to the best of our knowledge the first automated security testing framework to discover CSRF vulnerabilities." *ACM CCS 2017, arXiv:1708.08786, CC0*
>
> **Word choices**
> - *leverage*: *use*, *exploit*, *build on*
> - *novel*: *new*, or cut it, since "we propose" already says it
> - *comprehensively*: *fully*, *in detail*, or cut it

<sub>Shortened. The reference sentences are real output of `scripts/exemplars.py`. The full output also shows how common each word is in the bank and gives a real sentence for each choice.</sub>

> [!IMPORTANT]
> **It will not get AI-written text past GPTZero.** We tested it with GPTZero, in the open: no text an LLM wrote or rewrote came back human, whether the rewrite came from this skill or from three other humanizer skills. Human-written drafts came back human, including after proofread mode. If a detector score matters to you, the final sentences have to be yours. That is what the reference sentences and word choices are for. [The results](#how-it-was-tested)

## What's inside

- **Real sentences from papers published before AI writing tools.** This version uses about 100,000 sentences from papers published before 2020: abstracts, introductions, methods, results, discussions, and grant summaries from leading conferences and journals, each tagged by section, job (background, gap, aim, method, result, and so on), length, and field, with its source. Only CC0, CC BY 4.0, or US public-domain text ([`references/exemplars.tsv.gz`](references/exemplars.tsv.gz)).
- **Reference sentences for every sentence.** In model mode the skill searches the bank (fast, works offline) and the web (papers published before 2022, any section, not only abstracts) for each sentence, keeps the frame of the best match, swaps in only your facts, and lists three to five matches for you, each with its source or link. A checker stops copying: no topic words from a model sentence, and no run of six or more words unless it is a stock frame found in at least three papers ([`scripts/template_check.py`](scripts/template_check.py)).
- **Word choices.** Words and phrases that AI overuses (*leverage*, *delve*, *seamlessly*, *alongside*, *plays a crucial role*), with the plainer words that papers used before AI writing tools, how common each one is, and a real example ([`references/word-choices.tsv`](references/word-choices.tsv)).
- **A phrase dictionary.** Corpus-checked academic frames by section and job ([`references/phrases.md`](references/phrases.md)), and a list of six-word frames that appear in at least three papers, so ordinary academic phrasing never counts as copying.
- **24 tells** of AI-drafted academic prose, drawn from studies of scientific writing, from other humanizer skills, and from our own comparison of pre-2020 papers with matched AI text: empty openers and gap statements, trailing *-ing* clauses, missing articles and passives, flat sentence rhythm, stacked modifiers, and more.
- **Proofread for your own drafts.** It fixes grammar and word choice with the smallest change and leaves correct sentences alone. It was built with second-language writers in mind.
- **Nothing invented, nothing lost.** Numbers, citations, cross-references, defined terms, and hedges are frozen. A missing fact becomes `[[ADD: ...]]`, and the scanner checks that nothing changed.
- **No tricks.** No typos, homoglyphs, invisible characters, or rare synonyms. They damage the paper, can count as misconduct, and detectors catch them anyway.

Sizes and counts for each version are in [`CHANGELOG.md`](CHANGELOG.md).

## Why 2021

ChatGPT came out on November 30, 2022. Before then, authors did not draft papers with chatbots, which is why studies that measure AI writing in science use papers from before ChatGPT as their human baseline. 2021 was the last full year before it, so the name says what to aim for: write like 2021.

<p align="center">
  <img src="assets/chatgpt-release.png" alt="OpenAI's announcement page, ChatGPT: Optimizing Language Models for Dialogue, dated November 30, 2022" width="440">
  <br>
  <sub>OpenAI's announcement of ChatGPT, dated November 30, 2022 (© OpenAI). Screenshot of the copy the Internet Archive saved on December 2, 2022: <a href="https://web.archive.org/web/20221202010338/https://openai.com/blog/chatgpt/">web.archive.org</a>.</sub>
</p>

In this version, web searches take papers published before 2022, and the local sentence bank uses papers published before 2020, before GPT-3, to leave a margin. Authors back then used spell checkers, editors, and translation tools, but not chatbots. The name is the goal, not a date range: the bank can grow, but only with writing from before AI writing tools.

## Install

**Claude Code**

```text
/plugin marketplace add yueyueL/write-like-2021
/plugin install write-like-2021@write-like-2021
```

Or as a personal skill:

```bash
git clone https://github.com/yueyueL/write-like-2021 ~/.claude/skills/write-like-2021
```

**Codex, Cursor, Gemini CLI, and other agents**

```bash
npx skills add yueyueL/write-like-2021 --global --agent codex     # or --agent cursor, --agent '*'
```

**Claude.ai and Claude Desktop:** download `write-like-2021-skill.zip` from [Releases](https://github.com/yueyueL/write-like-2021/releases) and upload it in Settings under Skills, with code execution turned on.

**ChatGPT, Gemini, and other chat apps:** attach `write-like-2021-skill.zip` to a new chat and paste the block from [`prompts/chatgpt-instructions.md`](prompts/chatgpt-instructions.md) as your first message. If the chat can run code, it uses the same scripts. Turn on web search so it can find more reference sentences.

## Use it

Ask in plain words:

```text
Rewrite this paragraph from real pre-2022 sentences. ChatGPT drafted it.      → model
Proofread my abstract. I wrote it myself; English is my second language.      → proofread
Coach me through the introduction. Here are my notes.                         → coach
Show me plainer words for this paragraph.                                     → word choices
Check my abstract for AI tells before I submit.                               → check
```

| Mode | What it does |
|---|---|
| model | Rewrites an AI draft sentence by sentence from real sentences published before AI writing tools, then lists three to five reference sentences and word choices for each one. |
| proofread | Fixes errors in your own draft with the smallest change. Every correct sentence, term, and claim stays. |
| coach | Gives you a claim list, a paragraph plan, and reference sentences, then proofreads what you write. |
| check | Lists tells, empty frames, and rhythm problems. No rewrite. |
| polish | Edits in place and keeps the structure. |
| rebuild | Cuts filler, reduces a section to its claims, and writes it again from them. |
| interview | Asks up to five questions for facts only you know. |
| voice | Builds a profile of how you write from your own papers. |

The scripts need only Python 3:

```bash
python3 scripts/exemplars.py --section introduction --function gap --field security -n 5 "your sentence"   # reference sentences
python3 scripts/exemplars.py --words draft.md              # word choices with real examples
python3 scripts/exemplars.py --online --field security -n 5 "your sentence"   # more, from pre-2022 papers online
python3 scripts/scan.py draft.md                           # tells, rhythm, clauses, tell index
python3 scripts/scan.py rewrite.md --original draft.md     # numbers, citations, and names kept
python3 scripts/exemplars.py --check rewrite.md            # no six-word copies from the bank
```

## How it was tested

Results for version 1.0.0: 418 GPTZero scans (Advanced Scan, December 2026). Every input, output, and scan is in [`eval/`](eval/).

| Text | Scans | GPTZero said |
|---|---|---|
| Human-written arXiv abstracts from 2019 and 2020 | 32 | human, all 32 |
| Human-written drafts with planted grammar errors: as written, after proofread mode, and after a plain "fix the grammar" | 48 | human, all 48 |
| The same drafts after a plain "polish" request | 30 | mixed in 28 |
| AI drafts, and their rewrites by this skill (every mode) and by three other humanizer skills | 308 | AI, all 308 (one text only just: AI 56 to 57%) |

- No rewrite of an AI draft changed the verdict. GPTZero even has a label for AI text that was paraphrased. Later spot checks of model mode in ChatGPT and Claude also came back AI.
- Your own writing stays human when the edits stay small. A "polish" pushed human drafts to mixed; proofread mode did not.
- A free detector we used during development called six of seven rewrites human, and GPTZero disagreed on all six. A free detector's score is not a forecast of GPTZero's.

## FAQ

**Will it pass GPTZero?** Not for text an AI wrote; see [How it was tested](#how-it-was-tested). Use the reference sentences and word choices to write the final sentences yourself. That is the version that stayed human in our tests.

**Does it send my draft anywhere?** Web searches carry the sentence's job and a few topic words, never your sentences, numbers, results, or unpublished names. `--online` sends at most eight words that already appear in published papers, and shows them. Ask for offline mode to use the bank alone.

**I wrote my paper myself. Which mode?** Proofread. It fixes the English with the smallest changes and lists each one.

**Does it work with LaTeX?** Yes. It edits prose only and leaves commands, math, labels, citations, and comments alone.

**Which fields does the bank cover?** Mostly biomedicine, NLP, and computer vision, then physics and the social sciences, machine learning, systems, software engineering, security, and HCI. In this version, security and HCI are thin. Pull requests that add openly licensed papers are welcome.

## Responsible use

- The ideas, data, and claims must be yours. The skill changes how they are written, not what they say.
- Follow your venue's and funder's AI policy, and disclose AI help where it is required.
- Detectors flag non-native and formal English more often than other human writing (Liang et al., 2023), so a detector score alone proves nothing.

## Acknowledgments

- [blader/humanizer](https://github.com/blader/humanizer), [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic), and [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer) (all MIT) gave us the tell format, the rebuild procedure, and claim-evidence discipline. All three were tested in the same benchmark.
- The research behind the tells is listed in [`references/sources.md`](references/sources.md), including Kobak et al. 2025, Juzek and Ward 2025, and Liang et al. 2024.
- The sentence bank uses openly licensed text from arXiv, the ACL Anthology, PLOS, eLife, PubMed Central, Royal Society Open Science, New Journal of Physics, Physical Review X, PNAS, PACMPL, TACL, and NSF award abstracts.

## Contributing

Read [`AGENTS.md`](AGENTS.md) and run `python3 scripts/validate.py` before you open a pull request. New tells need evidence, and new examples must not invent facts.

## License

MIT for the code and the instructions. Sentences in the bank keep their original licenses (CC0, CC BY 4.0, or US public domain), recorded for each sentence. The screenshot in `assets/chatgpt-release.png` belongs to OpenAI and is shown only to document the release date.
