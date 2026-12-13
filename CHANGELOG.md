# Changelog

## 1.0.0 - 2026-12-13

First public release.

- Model mode rewrites an AI draft sentence by sentence from real sentences published from 2010 to 2019. For each sentence it lists three to five reference sentences with their sources, plus plainer word choices shown in real sentences, so you can write your own version.
- Web search for reference sentences: in Claude, ChatGPT, and other chats with search, model mode also finds sentences in papers published before 2022 on the web, from any section of the paper, quoted word for word with the link and year. In agents whose Python can reach the internet, `scripts/exemplars.py --online` adds abstract sentences from Crossref, Europe PMC, arXiv, and OpenAlex. Searches carry only topic words, never the draft.
- Sentence bank: 100,040 sentences from papers published from 2010 to 2019 (`references/exemplars.tsv.gz`), each with its source and license. Only CC0, CC BY 4.0, or US public-domain text.
- Word choices: 96 AI-favored words and phrases with plainer alternatives (`references/word-choices.tsv`, `scripts/exemplars.py --words`).
- Phrase dictionary: corpus-checked frames (`references/phrases.md`) and 35,039 six-word frames found in at least three papers (`references/generic-frames.tsv.gz`).
- Proofread, coach, check, polish, rebuild, voice, and interview modes; 24 tells; a scanner and checkers that need only Python 3.
- GPTZero results from December 2026 are in `eval/`: every text an LLM wrote or rewrote scored AI, this skill's rewrites included, and human-written drafts stayed human after proofread mode.
