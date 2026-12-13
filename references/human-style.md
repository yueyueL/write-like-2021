# Human academic style targets (2010 to 2019 corpus)

Measurable style targets derived from 26,441 pre-LLM academic documents (25,667 top-venue abstracts across eight disciplinary groups, 774 NSF grant abstracts, and 3,998 sectioned full papers totaling 632,038 sentences), contrasted against 446 blind matched AI texts and 13,200 papers from 2025 to 2026.

Apply these targets in `polish`, `rebuild`, `model`, and `coach` modes. Do not apply them in `proofread` mode, where the author's own sentences stay intact. A voice profile overrides these defaults whenever the two differ.

## Sentence length and rhythm

Across 632,038 pre-2020 sentences, the empirical length tertiles are:

- Short (S): 19 words or fewer.
- Medium (M): 20 to 27 words.
- Long (L): 28 words or more.

AI drafts and previous LLM rewrites starve Long sentences and crowd into uniform 16 to 25 word middle runs. Human papers mix Short anchors with Long detail sentences, keep wide length dispersion, and lengthen slightly toward the end of a paragraph.

Preferred transitions within a paragraph (measured per 100 consecutive pairs or triples in human abstracts, introductions, and discussions versus matched AI):

- Use `S+L` (10.2 to 11.0 human vs. 7.9 AI), `L+S` (8.8 to 9.9), `M+L` (10.4 to 13.0 vs. 7.3 AI), `L+M` (9.4 to 12.1 vs. 6.5 AI), `S+S+L` (3.1 to 3.7 vs. 2.6 AI), and `L+S+L` (2.8 to 4.5 vs. 1.2 AI).
- Avoid repeating `S+M`, `M+S`, `S+M+M`, or `M+M+M` loops: matched AI overuses all four (`S+M` 18.3 vs. 12.8 human; `S+M+M` 6.6 vs. 4.4 human).
- Avoid flat runs: three consecutive sentences whose lengths lie within 5 words of each other.
- Include at least one `S` (<=19 words) and at least one `L` (>=28 words) sentence in every paragraph of four or more sentences.
- Let paragraphs grow or stay steady toward the closer rather than shrinking to a clipped final sentence (human abstracts open at median 20 words and close at 24; discussions open at 24 and close at 28).

## Clause structure, voice, and noun density

Published human papers and matched AI drafts both average about 2.4 to 2.5 clauses per sentence. They diverge sharply on clause type, clause position, voice, and noun compression:

- Fronted subordinate clauses: human abstracts front only 9.9% of subordinate clauses (83.5% come after the main verb); matched AI fronts 20.4%, especially `"To evaluate/assess [X], we ..."` (8.6x AI) and `ADVCL+SUBJ+V+OBJ` (3.0x AI). Limit fronted adverbial or infinitival openers to at most one per paragraph.
- Preferred subordination: human papers rely on finite relative clauses (`that`/`which`, 29.0 vs. 19.8/100 sentences in AI), `that`-complements (24.2 vs. 20.0), and post-verbal infinitives (34.2 vs. 21.8).
- Trailing `-ing` phrases: human papers average 3.4 to 5.9 per 100 sentences, whereas 2025 to 2026 abstracts surged to 16.2 per 100 sentences. End on the claim, or use a finite clause.
- Passive voice: human papers use 18.5 to 31.4 passives per 100 sentences (22.2 in abstracts, 23.8 in introductions, 25.3 in related work, 31.4 in methods), versus 6.7 in matched AI. Keep passive constructions where the object, procedure, or state is the natural topic.
- Function words and articles: human papers average 72 to 85 articles (`a`, `an`, `the`) per 1,000 words and use plain `of`, `is`, `are`, `be`, and `can`. Matched AI drops articles to 46.0 per 1,000 words by compressing ideas into dense pre-modified noun stacks (15.3 stacked adjectives/1k vs. 10.1 human; 17.1% noun chunks of 4+ words vs. 12.6% human). Unpack 4+ word noun chains with `of`, `in`, `for`, `that`, or `which` and normal articles.
- Separate stacked comparisons: when a sentence compares more than two conditions, populations, or metrics, split the comparison across clauses or adjacent sentences instead of packing nested modifiers into one noun phrase.
- Lexical repetition (MATTR-100): human introductions and related work sit at 0.71 to 0.72, while AI hits 0.78 to 0.80 because models rotate near-synonyms (`method`, `framework`, `approach`, `technique`). Repeat defined terms plainly.
- Clarifiers and hedges: pre-2020 human prose regularly uses `e.g.,` and `i.e.,` for inline examples and definitions, and hedges interpretations in discussions (10.5 hedges/1k words) and introductions (3.4/1k).
- Subject-verb compatibility: avoid attributing human decisions or cognitive acts to tables, sections, or abstract nouns ("Figure 1 separates...", "The Methods section excludes..."). Name the authors ("we") or use the passive ("Samples were excluded...").

## Targets by section type

Medians from the 2010 to 2019 corpus (all quotes are 25 words or fewer from CC0, CC BY 4.0, or US public-domain papers).

| Section | Mean words | SD / CV | Opener -> closer | Passive / 100s | Trailing `-ing` / 100s | Articles / 1k | Hedges / 1k | Primary tense |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Abstract | 23.8 | 7.5 / 0.32 | 20 -> 24 | 22.2 | 5.9 | 74.9 | 0.0 to 2.0 | Present (70%), past (7%) |
| Introduction | 26.8 | 11.3 / 0.43 | 24 -> 26 | 23.8 | 5.4 | 75.9 | 3.4 | Present (68%), pres. perf. (7%) |
| Related work | 24.5 | 10.5 / 0.43 | 21 -> 22 | 25.3 | 3.8 | 72.1 | 1.4 | Present (55%), past (11%), pres. perf. (11%) |
| Method | 25.1 | 12.6 / 0.50 | 23 -> 21 | 31.4 | 3.4 | 82.7 | 1.1 | Present (62%), past (16%) |
| Results | 23.7 | 11.4 / 0.48 | 23 -> 21 | 21.1 | 3.9 | 85.2 | 2.9 | Present (71%), past (13%) |
| Discussion | 27.5 | 10.8 / 0.39 | 24 -> 28 | 24.2 | 4.9 | 73.6 | 10.5 | Present (53%), past (15%) |
| Conclusion | 23.6 | 7.6 / 0.33 | 21 -> 24 | 18.5 | 4.4 | 73.5 | 0.0 to 2.0 | Present (59%), past (18%) |
| Grant (NSF) | 27.3 | 9.9 / 0.37 | 25 -> 28 | ~20 | 4.6 | 73.6 | 0.0 to 2.0 | Present (50%), future `will` |

Note: biomedical abstracts and methods use past tense more heavily than computer science (26% past in life sciences abstracts vs. 2% to 9% in CS/ML). Match the author's field.

### Abstract

Open with domain background (71% of pre-2020 abstracts) or straight into the aim (17%); rarely open with a bare gap (1%). Keep methods and results aligned: every reported metric or population should trace back to the method introduced earlier in the abstract. End on a concrete finding or consequence, not significance boilerplate.

> "We propose a general model for predicting sets that properly respects the structure of sets and avoids this problem." (arXiv:1906.06565, NeurIPS 2019, CC0)

### Introduction

Take space for domain context before naming the gap, rather than jumping into generic gap claims or prematurely listing evaluation numbers in the first two paragraphs. Keep citations dense (median 12.8 parenthetical citations/1k words) and use relation openers (`however`, `although`, `for example`; 14.8% of sentences) instead of additive chains.

> "However, it is unclear which merozoite antigens are important targets of naturally acquired immunity." (PMC2808214, PLOS Medicine 2010, CC-BY-4.0)

### Related work

Group prior studies by approach or assumption, keep passive constructions natural (25.3/100 sentences), and repeat core task terms (MATTR ~0.71) instead of rotating synonyms. Use present perfect for lines of work and past tense for individual papers.

> "For example, Collobert and Weston (2008) proposed a multitask framework using weight-sharing between networks that are optimised for different supervised tasks." (ACL:P17-1194, ACL 2017, CC-BY-4.0)

### Method

Highest passive rate (31.4/100s), highest length spread (SD 12.6 words, CV 0.50), highest article density (82.7/1k), and lowest trailing `-ing` rate (3.4/100s). Keep procedural passives, exact units, and repeated parameter names (MATTR 0.68).

> "These laboratories were chosen from those that regularly participate in the European Antimicrobial Resistance Surveillance System (EARSS)." (PMC2796391, PLOS Medicine 2010, CC-BY-4.0)

### Results

Short-to-medium mean (23.7w) with wide spread (SD 11.4w, CV 0.48), dense numbers (5.0/100 words), high article use (85.2/1k), and low MATTR (0.67) because metrics, groups, and conditions repeat plainly. State measurements directly without evaluative adverbs.

> "The majority of regional clusters extended beyond national boundaries and 74% of all isolates that occurred in these clusters were MRSA." (PMC2796391, PLOS Medicine 2010, CC-BY-4.0)

### Discussion

Longest sentences (mean 27.5w, closer median 28w), highest hedging (10.5/1k words), and highest relation-opener rate (17.2% of sentences). Separate observed findings from hedged explanations, and tie limitations to specific study design choices.

> "Our data suggest that WldS may protect axons by directly substituting for loss of endogenous Nmnat2 after injury or other stresses." (PMC2811159, PLOS Biology 2010, CC-BY-4.0)

### Conclusion

Short section (paragraph median 103 words) with clear `we` statements (30.0/1k), past or present-perfect summary of what was shown, and one concrete next step rather than inflated significance claims.

> "Future research might therefore offer the possibility to individually tailor therapeutic interventions by means of non-invasive brain stimulation [66]." (PMC4280108, PLOS Biology 2014, CC-BY-4.0)

### Grant proposal

Longer, analytical sentences (mean 27.3w, SD 9.9w, closer 28w), present tense for current state and `will` for planned work and outcomes. Ground every claim of impact in named methods, groups, or deliverables.

> "This project evaluates six teaching strategies (interventions) within an ethics of care approach, four at the sophomore level and two at the senior design level." (NSF-1245464, NSF 2013, US-PD)
