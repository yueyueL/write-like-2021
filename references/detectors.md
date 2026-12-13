# AI detectors: what they measure and what the tests found

The goal of this skill is prose that reads like the author wrote it. Detectors are one way to check that, and the one editors and funders use, so it helps to know how they work. Never promise a score. In short: in our December 2026 test, GPTZero recognized every text an LLM wrote, however it was rewritten (see "Our GPTZero test").

## How current detectors work

- GPTZero (version 5, 2026) is a trained deep classifier with a hierarchy of classes: human, AI, and mixed, with "AI paraphrased" as a subclass of AI. GPTZero's support pages say the paraphrase class covers text run through a humanizer or bypasser tool and text a person reworded by hand. Its Advanced Scan highlights the sentences that contribute most to the verdict. Perplexity and burstiness, the measures GPTZero started with, are now only one signal among several.
- GPTZero's "AI vocabulary" list (phrases used at least two to three times more often by AI) is shown to users but, according to GPTZero, is not tied to the AI score. An independent test found that a classifier built on that vocabulary alone performs far worse than one trained on the full vocabulary, and close to chance on Claude-written essays (Schmalz and Tack, BEA 2025).
- Other commercial detectors (Turnitin, Pangram, Originality.ai, Copyleaks) are also trained classifiers. Pangram additionally reports thousands of overused phrases.
- Open-source zero-shot detectors such as Binoculars (Hans et al., ICML 2024) compare how surprising a text is to two related language models. Fine-tuned open classifiers such as desklib/ai-text-detector-v1.01 (DeBERTa-v3-large, trained on the RAID benchmark) are free to run locally; we use both as rough proxies during development.

## What does not work

- Synonym swaps and vocabulary cleanup alone. They improve the prose but leave the content, order, and emphasis that the classifier recognizes.
- Paraphrasing tools and "humanizer" services. Detectors are trained on their output; GPTZero labels it AI paraphrased.
- Translating to another language and back.
- Reordering sentences while keeping every sentence.
- Typos, homoglyphs, invisible characters, odd spacing, and random rare words. These are adversarial tricks: they damage the paper, can count as misconduct, and are detected.
- Chopping prose into short sentences. Published academic prose averages roughly 20 to 30 words per sentence; a page of short declaratives is unusual for a human academic.

## What a published test found

Evidence from the rebuild-mode notes of matsuikentaro1/humanizer_academic (one commercial detector with document verdicts and sentence highlights; LLM-drafted introductions and discussions in sleep and psychiatric epidemiology):

- Rewording in place, however thorough, did not change the verdict.
- Deleting redundant content followed by rewriting from a keyword list of claims, by a writer that never saw the draft, moved roughly half to two thirds of sections from "AI" to "human". In a frozen run on 13 sections, 10 passed.
- The writer's model family mattered: on the same claim list, one model's text was judged human, another's borderline, and a third's AI.
- Rebuilt sections that passed shared about 20 to 30 percent of their four-word sequences with the draft; above about 35 percent they tended to fail.
- The sentences that detectors marked were mostly the opening restatement of results, generic gap and aim sentences, list-like limitation sentences, closing sentences, and hedged mechanism or implication sentences. Cited statements of earlier work in a reporting form were marked least.
- Sections dense with statistics, and limitations written as lists of one-sentence items, resisted every method.
- Asking a language model whether a text "sounds natural" ran against the detector, so do not use that as a check.

Our pilot with two open-source proxies agreed with these notes: on two AI-drafted passages, vocabulary cleanup left the free classifier's AI probability at 1.00, rebuilding from a claim ledger lowered it to 0.05 and 0.11, and rebuilding with author-supplied specifics lowered it to 0.001 and 0.003. GPTZero did not agree.

## Our GPTZero test (December 2026)

GPTZero Advanced Scan, 330 scans taken by a browser agent with the protocol below. Each text was scanned two or three times. Rows and per-sample tables are in the project's `eval/results/`.

- 16 human-written arXiv abstracts from 2019 and 2020: human in all 32 scans (AI 0%).
- 7 AI drafts, and their rewrites by blader/humanizer, AIScientists-Dev/academic-humanizer, matsuikentaro1/humanizer_academic, and this skill's polish, rebuild, and rebuild with the author's answers: AI 100% in every scan.
- This skill used in claude.ai (rebuild, rebuild with answers, and a blind writer on a second Claude model): AI 100% in every scan.
- Ten new drafts in other fields and genres, written for the test, and their rebuilds with and without answers: AI 100% in every scan.
- Four candidate edits to this skill, tested A/B: AI in every scan. One control text was scored "uncertain" (AI 56 and 57%, mixed 44 and 43%) in both of its scans; nothing else left 100%.
- Several rebuilds carried GPTZero's "Possible AI Paraphrasing" headline.
- The free local classifier (desklib/ai-text-detector-v1.01) had judged six of seven rebuilds human. A free detector is not a forecast of GPTZero.

Only the sentence shading still differed. About one highlighted sentence in five was dark amber; a little over half of those were tells listed in SKILL.md (generic limitations, fellowship boilerplate, contribution lists, openers), and most of the rest were plain factual sentences that relate to nothing around them. Edits aimed at the shading moved it by less than two runs of the same text already differ.

What this means: style does not buy a detector verdict for text an LLM wrote, and author-supplied specifics did not either. Text that detectors score as human is text a person wrote. The skill can still remove the sentences reviewers notice and keep every fact intact.

## Human text that a model polished

- Saha and Feizi (Findings of ACL 2025) tested twelve detectors on about 15,000 human texts that a model had polished to different degrees. The detectors "frequently flag even minimally polished text as AI-generated" and struggle to tell degrees of AI involvement apart.
- GPTZero added an "AI Polished" tag in June 2025, under its Mixed class. It was trained on human texts that a model was asked to "polish" or "rewrite", and edits too close to the original were left out of that training. On GPTZero's own benchmark of AI-edited documents, its June 2025 model put 65 percent in Mixed with the tag, 24 percent in AI, and 11 percent in human.
- For the author's own draft, every rewritten sentence moves the text away from the author, for a reader and for a detector. Proofread mode therefore changes only what is wrong. Whether GPTZero still scores a proofread text human is what the project's own-writing test (`eval/own-writing/`) measures. Until it has run, promise nothing.

## Testing protocol

Use it when you want to measure, not as a target to optimize at the expense of the paper.

1. Test whole sections of at least 250 words. Shorter passages give unstable results.
2. Scan the original and the rewrite in the same session and with the same detector settings (for GPTZero, Advanced Scan). Record: the predicted class, the AI, mixed, and human probabilities, the AI-paraphrased probability if shown, any tag (such as AI Polished), and the highlighted sentences.
3. Scan each text twice. If the two runs disagree, report both.
4. Read the highlighted sentences. They are usually frame sentences that the rewrite should not have kept.
5. Never edit only the highlighted sentences until the score drops. That optimizes against one detector version and usually makes the prose worse.
6. Do not use a free detector as a stand-in for GPTZero. Ours called six of seven rebuilds human; GPTZero called all seven AI.

## Bias and fairness

Detectors misclassify human writing too. Liang et al. (Patterns, 2023) found that several detectors labeled most TOEFL essays written by non-native English speakers as AI-generated, while classifying essays by US students correctly. Formal, plain, and formulaic writing is at higher risk. A high score on text the author wrote is not evidence of AI use, and a low score is not proof of human authorship.

## Disclosure

Most publishers allow AI-assisted language editing and some require you to disclose it; many prohibit listing AI as an author and hold authors responsible for every claim. Funders differ: the NIH (NOT-OD-25-132) will not treat applications substantially developed by AI as the applicant's original ideas. Check the policy of each venue and funder, keep the ideas and data your own, and disclose as required. This skill does not change those obligations.
