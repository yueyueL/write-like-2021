# Proofread: correcting the author's own English

Proofread mode corrects a draft the author wrote and keeps it theirs. This file covers what to fix and what to leave. It also covers how much to change and which errors are common in academic English by non-native writers.

## Why the edit stays small

- A reader should not be able to tell which sentences you touched. The author's plain phrasing, rhythm, and order of ideas are part of their voice. They are not errors.
- Detectors count AI polishing as AI involvement. Saha and Feizi (Findings of ACL 2025) tested twelve detectors and found that they "frequently flag even minimally polished text as AI-generated".
- GPTZero added an "AI Polished" tag to its Mixed class in June 2025. It was trained on human texts that a model was asked to polish or rewrite, and edits too close to the original were left out of that training. The smaller and more local your edit, the more the text stays the author's.
- Nobody can promise a detector result. Never tell the author that a proofread text will pass.

## The standard

Fix what a careful editor in the field would mark as wrong or unclear. Leave text that is merely plain, long, or repetitive, or that you would have written differently. When unsure, leave it, or list it under "Worth a look".

## Fix

The CoNLL-2013 shared task on grammatical error correction used essays by non-native students at the National University of Singapore. It targeted five error types: articles and determiners, prepositions, noun number, verb form, and subject-verb agreement. Of all error types, articles and prepositions are among the most frequent for learners of English (Ng et al. 2013). Check these first. Items marked (scan) are also flagged by `scripts/scan.py`, so authors can find them without a model.

### Articles and determiners

- A singular countable noun needs an article or another determiner: "we propose method that" → "we propose a method that".
- Use no "the" before a plural or an uncountable noun used in general: "The deep learning models need the large datasets" → "Deep learning models need large datasets".
- Use "the" before a noun made specific by an of-phrase, a superlative, an ordinal, or "same": "at end of training" → "at the end of training"; "in same way" → "in the same way".
- Do not put "a" or "an" before an uncountable noun: "a research", "an information" → "research", "information". Or use a countable noun: "a study", "a piece of information".

### Number and agreement

- The verb agrees with the head of the subject, not with the nearest noun: "The accuracy of the models are high" → "is high".
- "Each" and "every" take a singular noun and verb: "each node have" → "each node has".
- Uncountable noun made plural (scan): informations, feedbacks, softwares, equipments, knowledges, researches, advices, evidences → information, feedback, software, equipment, knowledge, research or studies, advice, evidence. Leave "works" where the field uses it for papers, as much of computer science does.
- Use a plural after numbers and quantifiers: "three dataset" → "three datasets"; "a small portions of" → "a small portion of".
- Write "the number of X is" and "a number of X are". Use "amount" for uncountable nouns and "number" for countable ones.

### Verb forms and tense

- Follow the tense conventions of the section. Use the present for what the paper does and for established knowledge, the past for what this study did and found, and the present perfect for work up to now. Fix a tense switch that has no reason; leave a pattern the author uses consistently.
- Use the base form after a modal or "to": "can improves" → "can improve"; "to evaluated" → "to evaluate".
- allow/enable to + verb (scan): these verbs take an object before "to", or an -ing form. "allows to detect" → "allows us to detect" or "allows detecting". Use the object the sentence implies; if there is none, use -ing.
- suggest/recommend to + verb (scan): use -ing or a that-clause. "we suggest to use" → "we suggest using".
- "is consisted of" → "consists of"; "comprises of" → "comprises" or "consists of"; "lacks of" → "lacks"; "worth to do" → "worth doing"; "can be able to" → "can"; "capable to do" → "capable of doing" (all scan).
- An embedded question keeps statement order: "we ask how long do they last" → "we ask how long they last".

### Prepositions and fixed phrases

Fix the preposition and keep the other words.

- discuss about → discuss; emphasize on → emphasize; despite of → despite; besides of → besides (all scan).
- consist from/by → consist of; depend of → depend on; different with → different from; similar with → similar to; the same with → the same as; compared than → compared with (all scan).
- in the same time → at the same time; in the other hand → on the other hand; pay attention on → pay attention to (all scan).
- Also common: focus in → focus on; result to → result in; impact to → impact on; effect to → effect on; based in (for a method) → based on; devote efforts on → devote efforts to; implications on → implications for; interested on → interested in.
- Verb and noun pairs: make an experiment → run or conduct an experiment; do a research → do research or conduct a study.

### Word form and word choice

- Watch for an adverb used where an adjective belongs, or the reverse: "significant improves" → "significantly improves"; "a high accurate model" → "a highly accurate model".
- Words often confused: affect and effect, principal and principle, lose and loose, complementary and complimentary, discrete and discreet, rise and raise.
- more + comparative ("more better", "more faster") → drop "more"; "the most of the" → "most of the"; "existed methods" → "existing methods"; "the reason is because" → "the reason is that"; "according to me/us" → "in my view" or "in our view"; "as following:" → "as follows:" (all scan).
- Spoken register in a paper: "a lot of", "lots of", "get", "till" → "many" or "much", "obtain" or "become", "until". Change these only where the rest of the text is formal.

### Sentences and punctuation

- Use one connective for one relation. "although ..., but" (scan): "Although the model is small, but it is accurate" → "Although the model is small, it is accurate". "because ..., so" (scan): "Because the data are noisy, so we filter them" → "Because the data are noisy, we filter them".
- Comma splices: "The scheduler is simple, it uses one queue" → "The scheduler is simple; it uses one queue" or "The scheduler is simple and uses one queue". Use the smallest repair.
- No comma before a reported clause (scan): "This explains, why" → "This explains why".
- A modifier must attach to its subject: "Using a kinematic model, the flow was simulated" → "Using a kinematic model, we simulated the flow". Make the smallest change that gives the modifier a subject.
- "This", "it", or "they" with two possible referents: add the noun ("this delay").
- Watch for an abbreviation used before it is defined, defined twice, or written two ways. When a term is written two ways (data set and dataset), use the author's majority form.

## Leave

- Plain words and repeated key terms. Repeating a defined term is correct in academic writing.
- Long sentences a reader can follow, the passive voice, "In this paper, we", "Firstly", a consistent spelling (US or UK), and the author's own terms.
- Phrasebank frames whose slots carry facts, and the author's connectives and hedges at the strength they chose.
- Everything polish would change: AI-vocabulary words the author chose, triads, signposts, the order of ideas. Mention them under "Worth a look" only if they hurt clarity.
- Numbers, units, symbols, citations, LaTeX, and code.

## How much to change

A competent draft by a non-native writer usually needs one word in twenty to one in ten changed. If a sentence needs more than three fixes, make them and reread it. If it is still hard to follow, propose a rewrite under "Worth a look" instead of applying it.

If your changes pass about 15 percent of the words, stop and undo every change that is not a fix. `scripts/scan.py corrected.md --original draft.md` prints the share of words changed. For comparison, in this project's benchmark the humanizers that edit in place changed 24 to 64 percent of the words of an AI draft, and rebuild changed 61 to 80 percent.

## Examples

These are invented sentences in the style of real drafts.

Before:
> The performance of proposed method are evaluated on three dataset, and the results shows that it outperform the baseline in term of accuracy.

After:
> The performance of the proposed method is evaluated on three datasets, and the results show that it outperforms the baseline in terms of accuracy.

Changes: proposed method → the proposed method (article); are → is (agrees with "performance"); three dataset → three datasets (number); results shows → results show (agreement); it outperform → it outperforms (agreement); in term of → in terms of (fixed phrase).

Left as written: the passive "is evaluated", the subject "The performance of", and the sentence length. A polish would have changed all three.

Before:
> To solve this problem, we design a lightweight scheduler, it assigns each job to the node with least load and allows to migrate the jobs when node fails.

After:
> To solve this problem, we design a lightweight scheduler that assigns each job to the node with the least load and allows the jobs to migrate when a node fails.

Changes: ", it assigns" → "that assigns" (comma splice); least load → the least load (article with a superlative); allows to migrate the jobs → allows the jobs to migrate (object before "to"); node fails → a node fails (article).

Before:
> Although many researches have been done for this problem in the past decades, but they mostly focus in the single-machine setting which make them hard to be used in the real clusters.

After:
> Although many studies have been done on this problem in the past decades, they mostly focus on the single-machine setting, which makes them hard to use in real clusters.

Changes: researches → studies (uncountable noun); for this problem → on this problem (preposition); ", but" removed (one connective); focus in → focus on (preposition); setting which make → setting, which makes (non-restrictive clause; agreement); hard to be used → hard to use; the real clusters → real clusters (general plural).

Worth a look (not applied): the sentence is long and "which" refers to a whole idea. If the author wants, it could be two sentences: "Many studies have addressed this problem in the past decades, but most assume a single machine. This assumption makes them hard to use in real clusters."

## Reporting changes

- Write one line per change: old → new (reason in a few words). Quote only the words that changed, with a word of context if needed to find them.
- Group repeated fixes: "added 'the' before 'proposed method' (4 times)".
- For a long file, give the counts by type, then the ten most important changes.

## Sources

- Ng, Wu, Wu, Hadiwinoto, and Tetreault. The CoNLL-2013 Shared Task on Grammatical Error Correction. CoNLL 2013. https://aclanthology.org/W13-3601/
- Saha and Feizi. Almost AI, Almost Human: The Challenge of Detecting AI-Polished Writing. Findings of ACL 2025. https://aclanthology.org/2025.findings-acl.1303/
- GPTZero. Behind the scenes: introducing "AI Polished" (June 2025). https://gptzero.me/news/behind-the-scenes-introducing-lightly-edited-by-ai/
