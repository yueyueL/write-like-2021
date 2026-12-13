# Vocabulary and phrases

How to use this list:

- Tier 1 words are rare in human academic prose and common in model output. Replace them on sight unless they are terms of art or part of a quotation.
- Tier 2 words are normal academic words that models overuse. One is fine. Three or more in a paragraph are a tell: keep the one that carries meaning and replace the rest.
- Phrases are frame moves. Replacing the words is not enough; replace the sentence with this paper's content (SKILL.md, section A).
- Never replace a watched word with a rare synonym ("delve" to "plumb", "showcase" to "evince"). Use the plain word, or the fact the word was standing in for.

`scripts/scan.py` uses the same lists. Keep the two in sync.

## Tier 1: replace on sight

| Word | Use instead |
|---|---|
| delve (into) | study, examine, look at, analyze; or say what was found |
| underscore (meaning emphasize) | show, confirm, make clear; often cut the sentence |
| showcase | show, demonstrate (if it is a demonstration), present |
| intricate, intricacies | complex, detailed; or name the parts |
| meticulous(ly) | careful(ly); or describe the procedure |
| commendable | cut, or state what is good about it |
| pivotal | central, main, decisive; or give the evidence of importance |
| realm | field, area; often cut ("in the realm of security" to "in security") |
| garner | get, receive, attract |
| boast | has |
| groundbreaking | new, first; or state what it made possible |
| tapestry | cut |
| testament (to) | evidence (of), shows |
| invaluable | useful; or say for what |
| noteworthy | cut, or say why it matters |
| unwavering | cut |
| seamless(ly) | without manual steps, directly; or say what is integrated |
| multifaceted | has several parts; name them |
| interplay | interaction, relation between X and Y |
| burgeoning | growing; give the growth figure if known |
| uncharted | unstudied; name what has not been studied |
| unveil | present, report, release |
| harness, unlock (figurative) | use, make possible |
| landscape (figurative) | field, set of tools, market; or cut |
| cutting-edge | recent, current; or name the method |
| transformative | say what changes and for whom |
| holistic | complete, whole-system; or name what is included |
| synergy, synergistic | combined effect; say what each part adds |
| revolutionize | change; say how |
| paramount | most important; often cut |
| ever-evolving | changing |
| endeavor | work, project, effort |
| embark (on) | start, begin |
| elevate | raise, improve |
| bolster | support, strengthen |
| foster | encourage, support, build |
| navigate (figurative) | handle, deal with, work through |
| nuanced | detailed, mixed, qualified; or state the qualification |

## Tier 2: thin out clusters

crucial, key (adjective), notably, additionally, comprehensive, robust (outside its technical senses), leverage, enhance, facilitate, utilize, novel, significant(ly) (outside statistics), remarkable, profound, valuable, insights, potential(ly), diverse, various, particularly, ultimately, thereby, streamline, empower, advancements, align with, vital, essential, has emerged, promising, compelling, intriguing, furthermore, moreover, plays a role, in the context of, a wide range of.

Plain replacements: leverage to use; utilize to use; facilitate to help, allow, make easier; enhance to improve, increase; advancements to advances or progress; comprehensive to complete or full, or cut; novel to new, or cut when "we propose" already says it; significant to large or important, unless a test was run.

## Modifiers (§13)

The scanner counts these per 100 words. In our benchmark, human-written arXiv abstracts from 2019 and 2020 had a median of about 0.5 evaluative adjectives and 0.4 intensifiers per 100 words; the AI-drafted samples had 2.4 and 1.0. Three or more in one sentence is flagged as stacking.

- Evaluative adjectives: novel, innovative, comprehensive, robust, efficient, effective, scalable, powerful, promising, significant, substantial, crucial, critical, essential, important, valuable, rich, holistic, seamless, transformative, unprecedented, cutting-edge, state-of-the-art, rigorous, systematic, reliable, flexible, practical, sophisticated, remarkable, impressive, pressing, urgent, devastating, ambitious, meaningful, lasting, intricate, nuanced, unique, fundamental, vital, pivotal, invaluable, noteworthy, compelling, interdisciplinary, world-class, groundbreaking, profound, exceptional, outstanding, excellent.
- Intensifying adverbs: significantly, substantially, considerably, remarkably, highly, greatly, effectively, seamlessly, efficiently, increasingly, particularly, notably, deeply, truly, fundamentally, inherently, critically, extremely, incredibly, vastly, dramatically, markedly, meticulously, comprehensively, strategically, crucially, thoroughly, profoundly, tremendously.

Many of these are exact technical words in context (efficient algorithm, significant at p < 0.05). Count the ones that praise.

## Phrases by function

Several phrases below also appear in pre-AI phrasebanks such as the 2015 Academic Phrasebank (for example "plays a vital role in", "a growing body of literature", "sheds new light on", "Taken together, these results suggest"). They are tells when their slots are generic or when they are stacked, not when they carry this paper's facts and citations. See `moves.md`.

Openers (introduction, abstract, proposal):

- In recent years, X has attracted / garnered / received increasing attention
- With the rapid development / advancement of X
- X has emerged as a promising / powerful / transformative paradigm
- X plays a crucial / pivotal / vital role in Y
- In the era / realm / landscape of X
- A growing body of research

Write instead: a fact, number, case, or problem that belongs to this paper, with its citation.

Gap and aim:

- However, existing methods still suffer from / face several limitations
- X remains largely unexplored / underexplored / an open challenge
- To bridge this gap / To address these challenges / To fill this void
- In this paper, we propose a novel framework that leverages X to Y

Write instead: the closest named work, the condition under which it fails, and what this paper does differently.

Contributions:

- Our contributions are threefold / can be summarized as follows
- Bold labels (**Novel framework:**, **Comprehensive evaluation:**)
- Extensive experiments demonstrate the effectiveness of our approach

Write instead: claims a reader could check, each with its number or artifact.

Results and evaluation:

- significantly outperforms state-of-the-art baselines (with no test or number)
- achieves remarkable / impressive / superior performance
- The results demonstrate the effectiveness / superiority of

Write instead: the metric, the value, the comparator and its value, and the test if one was run.

Discussion and conclusion:

- These findings underscore / highlight the importance / need for
- This sheds light on / paves the way for / opens new avenues for
- has profound / far-reaching / important implications for
- provides valuable insights into / a deeper understanding of
- holds great promise / potential
- Taken together, / Overall, / In summary, (as a closer that restates)
- Future work should explore / investigate

Write instead: the specific consequence, the comparison with named prior findings, or a concrete next step.

Limitations:

- Our study has several limitations. First, the sample size may limit generalizability.
- may not fully represent / capture / generalize to
- Future work should use larger and more diverse samples

Write instead: the design choice, how it could bias the result, and in which direction.

Signposts and filler:

- It is worth noting that / It is important to note that / It should be noted that
- In this section, we will discuss
- As mentioned above / As discussed earlier
- In order to (to), due to the fact that (because), a large number of (many)

Contrast and rhetoric:

- not only X but also Y; not just X; It is not X, it is Y; Not X. Not Y. Z.; The question is not X, it is Y
- On one hand ... On the other hand (for two facts that do not conflict)
- False ranges ("from subtle tweaks to paradigm shifts", "from local clinics to global policy") where X and Y do not lie on one scale
- The key insight is: ...; The result? ...
- X, Y, and Z adjective triads (efficient, scalable, and robust) and stacked hyphenated compounds ("real-time, user-centric, privacy-preserving")

Corpus-checked academic frames and human alternatives to AI-favored phrasings (`across`, `alongside`, `evaluate across`, `to address this gap`) are in `phrases.md`.

Proposals:

- This project aims to address a critical gap
- innovative, transformative, cutting-edge, world-class, world-leading
- position [country] at the forefront of
- lasting / far-reaching benefits to industry, government, and the broader community
- one of the most pressing challenges of our time
- potential challenges will be mitigated through careful planning

Fellowships and personal statements:

- My passion for X was ignited / sparked
- my academic / research journey
- I am uniquely positioned to
- This fellowship represents a pivotal opportunity
- I have had the privilege of
- fostering / nurturing the next generation of researchers
- make a meaningful / lasting impact
- I am deeply committed to

Rebuttals and letters:

- We sincerely thank the reviewer for their insightful and valuable comments (before every answer)
- We appreciate the reviewer's thoughtful feedback
- We have carefully revised the manuscript accordingly

Chatbot residue:

- Certainly! Here is a revised version
- I hope this helps / Let me know if you would like
- As an AI language model
- [Insert citation], [Author, Year]

## Terms of art: leave these alone

robust optimization, robust statistics, robustness (as a measured property), loss landscape, fitness landscape, key (cryptography, databases), novel coronavirus, novel object (in vision tasks), statistically significant, significance level, potential (physics, chemistry), seamless cloning (graphics), foster care, harness (a test harness), landscape (ecology, geography), realm (in a quotation or a proper name), intricate (in a quotation).

## Evidence

Juzek and Ward (COLING 2025) found 21 focal words that spiked in scientific abstracts after ChatGPT and that ChatGPT overuses when it writes abstracts. Occurrences per million words in PubMed abstracts:

| Word | 2020 | 2024 | Increase |
|---|---|---|---|
| delves | 0.21 | 14.38 | 6,697% |
| delved | 0.12 | 2.90 | 2,240% |
| delving | 0.12 | 2.38 | 1,817% |
| showcasing | 0.59 | 8.79 | 1,396% |
| delve | 0.58 | 8.50 | 1,375% |
| boasts | 0.11 | 1.15 | 918% |
| underscores | 4.50 | 45.19 | 904% |
| comprehending | 0.56 | 5.58 | 899% |
| intricacies | 0.60 | 5.22 | 773% |
| surpassing | 1.37 | 10.50 | 667% |
| intricate | 6.22 | 44.22 | 611% |
| underscoring | 2.70 | 17.17 | 537% |
| garnered | 2.44 | 13.13 | 437% |
| showcases | 0.82 | 4.31 | 422% |
| emphasizing | 8.30 | 41.27 | 397% |
| underscore | 7.42 | 36.40 | 391% |
| realm | 2.25 | 10.85 | 381% |
| surpasses | 0.85 | 3.96 | 368% |
| groundbreaking | 0.87 | 3.75 | 330% |
| advancements | 12.49 | 47.17 | 278% |
| aligns | 1.55 | 5.68 | 267% |

Liang et al. (ICML 2024) ranked the adjectives and adverbs that ChatGPT-modified peer reviews overuse. The top of each list:

- Adjectives: commendable, innovative, meticulous, intricate, notable, versatile, noteworthy, invaluable, pivotal, potent, fresh, ingenious, cogent, ongoing, tangible, profound, methodical, laudable, lucid, appreciable.
- Adverbs: meticulously, reportedly, lucidly, innovatively, aptly, methodically, excellently, compellingly, impressively, undoubtedly, scholarly, strategically, intriguingly, competently, intelligently, hitherto, thoughtfully, profoundly, undeniably, admirably.

In ICLR 2024 reviews, the probability that a sentence contained "commendable", "meticulous", or "intricate" rose 9.8-, 34.7-, and 11.2-fold.

Kobak et al. (Science Advances 2025) compared word frequencies in more than 15 million PubMed abstracts from 2010 to 2024 and listed 900 words with excess use; 407 are style words rather than topic words. Beyond the words above, the style list includes: accentuates, additionally, adept, advancing, akin, amidst, avenue, bolster, burgeoning, commendable, compelling, comprehensive, crucial, culminating, delineates, elucidate, embracing, encompassing, endeavors, enhancing, exacerbating, facilitating, formidable, fostering, foundational, groundwork, harnessing, highlighting, impactful, imperative, insights, interconnectedness, interplay, invaluable, meticulously, multifaceted, necessitating, notably, noteworthy, nuanced, paving, pinpointing, pivotal, poised, pressing, profound, propelling, realm, refining, remarkable, revolutionizing, seamlessly, shedding, showcasing, strategically, streamlining, surpassing, transformative, uncharted, underexplored, underscoring, unparalleled, unraveling, unveiling, versatility. The full list is in the authors' repository, berenslab/llm-excess-vocab.

Two cautions. Word lists change with every model release, and GPTZero states that its AI-vocabulary feature is not tied to its AI score. Removing these words improves the prose; on its own it does not change a detector's verdict.
