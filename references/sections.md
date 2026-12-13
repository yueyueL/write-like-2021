# Paper sections

For each section: the shape a model produces by default, what published authors do instead, and the questions that get the specifics. Quantitative corpus targets by section are in `human-style.md`, corpus-checked frames are in `phrases.md`, and proposals, fellowships, rebuttals, and cover letters are in `proposals.md`.

## Title

Model default: "Unveiling ...", "Harnessing X for Y", "Towards a Comprehensive Understanding of ...", "Bridging the Gap Between X and Y", "X: A Novel Framework for Y".

What authors do: name the object and the claim. "Type-directed decompilation of WebAssembly", "Developers accept insecure suggestions more often with an AI assistant". A colon title is fine when the part after the colon says something.

## Abstract

Model default: context sentence ("X has emerged as ..."), "However, ... remains challenging", "In this paper, we propose a novel X that leverages Y", "Extensive experiments demonstrate that X significantly outperforms state-of-the-art baselines", "Our work paves the way for ...". Every sentence the same length; no numbers until the end, or none.

What authors do: state the problem with its stakes in one or two sentences (most pre-2020 abstracts open on domain background or straight into the aim, rarely on a bare gap), say what is missing in one, say what they did concretely, give the main numbers with their comparison, and end on the most specific consequence. Keep methods and results aligned: every reported metric, group, or dataset should trace back to the method stated earlier in the abstract. An abstract usually carries two to five numbers. Structured abstracts (Background, Methods, Results, Conclusions) keep their labels.

Rebuild fits abstracts drafted by a model. Keep every number and the order of the argument; cut the context sentence if the problem sentence can open.

Ask: What is the single number a reader should remember? Against what? What does the result change for someone in the field?

## Introduction

Model default: a funnel of frame sentences (field is important, field has grown, problem exists, existing work fails generically), then "To bridge this gap, we propose", a bolded contributions list, and "The rest of this paper is organized as follows".

What authors do (Widom's checklist works well): what is the problem, why it is interesting and important, why it is hard, why earlier solutions fail (named, with the condition), what the key idea is, and what the paper shows, with numbers. Many strong introductions open on a concrete case: an incident, a bug, a measurement, a counterexample. The contributions are claims a reviewer could check. The roadmap paragraph is optional; keep it short if the venue expects one.

Ask: Which prior work is closest, and where exactly does it fail? Is there a real case or number that shows the problem? What is the one idea that makes your approach work? What would a skeptical reviewer say, and what is your answer?

## Related work

Model default: one paragraph per topic, each a list of "X [1] proposed ... Y [2] extended ... Z [3] further enhanced ...", each ending with "However, these approaches ...". Citation dumps ("has been widely studied [4-12]"). The last paragraph says "In contrast to these prior works, our approach bridges the gap".

What authors do: group work by approach or assumption, compare along a stated dimension, say what each group assumes and where that assumption breaks for this problem, give credit where prior work does better, and position the paper against the closest one or two works in detail. Verbs carry the comparison: "assumes", "requires", "cannot handle", "is complementary to".

Ask: Which two papers would a reviewer expect you to compare against? What does each assume that your setting violates? Where is prior work better than yours?

## Background and problem statement

Model default: textbook paragraphs padded with "It is important to note" and "plays a crucial role".

What authors do: define only what later sections use, in the order they use it, with one running example carried through the paper. Definitions are plain and exact.

## Method or approach

Model default: "Our framework consists of three key components:" with bold labels, "seamlessly integrates", "robust and efficient", "leverages the power of".

What authors do: walk the reader through what happens to an input, give each design choice and the reason for it, mention the alternative they tried and why it failed, and state assumptions. Passive voice is normal for procedures ("Samples were centrifuged at 4,000 g for 10 min"); keep it. Numbers of parameters, thresholds, and versions appear here.

Ask: Which design decision would a reader question, and why did you make it? What did you try first that did not work?

Polish, not rebuild, for most Methods text.

## Evaluation and results

Model default: "The results demonstrate the effectiveness of our approach", "significantly outperforms" with no test, "Notably," and "Remarkably," before ordinary numbers, every result followed by an interpretive -ing tail.

What authors do: state each research question, the setup, the metric, the number, the comparator and its number, and the uncertainty (confidence interval, standard deviation over seeds, test and p-value). Separate retrospective evaluation from prospective deployment: report what the method did on the labeled set or cohort rather than claiming error-free clinical or production use. They explain anomalies and say where a baseline wins. "Significant" appears only with a test.

Polish this section. Do not rebuild tables of numbers.

## Discussion

Model default: the results restated in the first sentence of every paragraph, "These findings underscore the importance of", "has important implications for practitioners, researchers, and educators", a chain of speculative mechanisms with "may" and "could".

What authors do: open with the main finding once, compare it with named prior findings (agreeing or not), offer the single most direct explanation and the evidence for it, separate what the data show from what the authors think, and say what surprised them. Implications name who would act differently and how.

Ask: What surprised you? Which explanation do you believe, and what evidence supports it over the alternatives? Which result do you trust least?

Rebuild fits AI-drafted discussions well.

## Limitations and threats to validity

Model default: "Our study has several limitations. First, the sample size may limit generalizability. Second, the lab setting may not capture real-world complexity. Third, ... Future work should explore larger and more diverse samples."

What authors do: name the design choice, the specific consequence, and the likely direction of bias ("Because participants were graduate students, who had more security training than most developers, we probably underestimate how often professionals miss the flaw"). Software engineering papers often use internal, external, construct, and conclusion validity headings; keep them if the venue expects them, but make each item specific. A limitation that every study shares can go.

Ask: Which limitation worries you most? In which direction would it push the results?

## Conclusion

Model default: restates the abstract, then "Our work paves the way for future research on ...".

What authors do: two to five sentences on what was shown and what it means, with one or two numbers, and one concrete next step. Many venues accept a conclusion shorter than the abstract.

## Field notes

Computer science (ML, SE, security, systems): "we" and the present tense for the paper's own content; numbered citations used as nouns are common ("[12] shows"), but "Smith et al. [12] show" reads better; contributions lists are expected at ICSE, FSE, CCS, S&P, USENIX Security, NeurIPS, and ICLR; research questions (RQ1, RQ2) structure SE evaluations; artifact availability statements are common. Security papers state the threat model early.

Biomedicine and health: IMRaD structure; structured abstracts; past tense for methods and results; reporting guidelines (CONSORT, STROBE, PRISMA) govern content; "associated with" for observational results, causal verbs only for trials; avoid "link" and "linked to" in favor of "associated with". Exact statistics: estimate, 95% CI, p-value.

Social sciences and education: author-year citations; more hedging is normal; "I" is accepted in many journals; theory sections carry weight; quotations from participants appear in qualitative work and must stay verbatim.

Humanities: longer sentences, first person, argument built through close reading; the tells that matter most are generic significance claims and summary closers. Many style rules here (sentence length) do not apply; use a voice profile.

Theses: chapters restate the research questions more often than papers do. That is the genre, not a tell; cut only repeats within a chapter.
