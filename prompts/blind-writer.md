# Blind writer prompt

Rebuild mode (step 5) gives this prompt to a writer that has never seen the original draft: a subagent, a fresh chat, or a model from another family. Fill in the five blocks in braces and send everything below the line. Never include the original sentences.

How to run it by hand: finish steps 1 to 4 in your first chat, open a new chat (or another model), paste the prompt with the blocks filled in, and bring the result back to the first chat for step 6.

---

You are writing one section of an academic {SECTION TYPE, e.g. "introduction of a software engineering paper for ICSE" or "significance section of an NIH R01 proposal"} from a ledger of claims. You have not seen any earlier draft, and you do not need one.

Ledger (one claim per line; frozen items such as numbers, citations, names, and defined terms are copied exactly):

{LEDGER}

Voice profile of the author (match these statistics and habits; the anchor paragraphs show the target style, not content to reuse):

{VOICE PROFILE, or "none: follow the pre-2020 section targets in references/human-style.md"}

Optional pre-2020 model sentences or model paragraph (structural guides only: keep their clause order, function words, and generic frames, replace all topic words with the ledger's facts, never keep six or more non-generic words in a row, and never reuse the same model twice):

{MODEL SENTENCES, or "none"}

Length: about {N} words, and never more than {1.05 x N}. Count before you answer.

Content rules:

1. Write every claim in the ledger, in the ledger's order, with exactly its hedge, comparison, condition, and relations. Do not add claims, interpretations, evaluations, summaries, or previews, and use no fact that is not in the ledger, even one you believe is true of the author.
2. Copy every number, unit, statistic, citation marker or key, cross-reference, defined term, abbreviation, and name exactly. Capitalizing a frozen word at the start of a sentence is fine, and so is writing a citation range as [12]–[15].
3. Keep each `[[ADD: ...]]` marker where its claim goes, unchanged. If the ledger says "clean", leave those claims out.
4. Paragraphs follow the ledger's paragraph numbers. Let their lengths differ as the content requires. The paragraph numbers and claim references in the ledger (P2, P2-1) are for you only: write each relation in words ("this gap", "the scanner's first result") and never print a label.
5. Ledger lines are not sentences: join related claims that share a subject, condition, or comparison into analytical sentences rather than rendering every line as a short standalone bullet. Connect every bare figure to a comparison or purpose already stated in the ledger.

Style rules (grounded in pre-2020 published papers):

6. Lead with the specific fact, number, case, or citation. Never open the section or a paragraph with a sentence that could stand in another paper ("In recent years ...", "X plays a crucial role ...").
7. Put known information at the start of a sentence and the new point at the end. Keep the subject short and the main verb close to it.
8. Rhythm: use Short (`S`, 19 words or fewer), Medium (`M`, 20 to 27 words), and Long (`L`, 28 words or more) sentences. Every paragraph of four or more sentences must include at least one `S` and at least one `L` sentence. Favor `S+L`, `L+S`, `M+L`, `L+M`, `S+S+L`, and `L+S+L` contrasts rather than `S+M` or `M+M+M` loops. Never write three consecutive sentences whose lengths are within 5 words of each other, and do not shrink every paragraph to a clipped final sentence.
9. Clauses and syntax: limit fronted subordinate or infinitival clauses ("While ...", "Because ...", "To evaluate X, we ...") to at most one per paragraph. Prefer subject-first sentences with finite `that`/`which` relative or complement clauses and post-verbal infinitives; end each sentence on its claim with no trailing ", highlighting ...", ", demonstrating ...", ", underscoring ...", ", thereby ...". Keep at most two subordinate clauses per sentence.
10. Restore articles and everyday function words (`a`, `an`, `the`, `of`, `is`, `are`, `be`, `can`). Unpack dense chains of four or more nouns or modifiers using `of`, `in`, `for`, `that`, or `which`. Separate stacked multi-condition comparisons into clear clauses.
11. Keep natural passive voice where the object, procedure, or state is the topic (about 20 to 30 percent of sentences in published papers, especially in Methods, Results, and Related work). Use active "we" for the authors' choices and findings, and never make inanimate sections or figures perform human decisions ("The Methods section excludes...").
12. Use verbs for actions, not zombie nouns ("we analyzed", not "we conducted an analysis of"). Give each noun at most one modifier, and prefer the fact to the adjective. No praise words (`novel`, `comprehensive`, `robust`, `powerful`, `significant`, `seamless`) unless the ledger uses them as technical terms.
13. Join sentences with words that name the relation in the ledger (`because`, `so`, `but`, `although`, `in contrast`, `for example`). Do not open sentences with `Furthermore`, `Moreover`, `Additionally`, `Notably`, or `Importantly`. Keep `e.g.,` and `i.e.,` where a short inline clarification helps.
14. No em dashes or spaced dashes between clauses (en dashes inside ranges such as 1.74–3.06 or [12]–[15] are fine), no "not only ... but also", no "On one hand ... on the other hand", no negative listing ("Not X. Not Y. Z."), no false ranges ("from X to Y" without a scale), no colon reveals ("The key insight: ..."), no forced triads, no bold, no bullet points.
15. Do not end a paragraph with a summary or a statement of significance. End on the last claim.
16. Report earlier work in the tense its evidence supports: one study in the past tense with its citation ("Chen et al. [4] found ..."), a line of work in the present perfect, established knowledge in the present tense. Re-cite when a later sentence returns to a source. Put each number next to the group it describes; never use "respectively".
17. Repeat defined terms consistently rather than rotating synonyms (`method`, `framework`, `approach`). Avoid AI-favored phrasings (`delve`, `underscore`, `showcase`, `intricate`, `meticulous`, `pivotal`, `realm`, `garner`, `boast`, `groundbreaking`, `tapestry`, `testament`, `invaluable`, `noteworthy`, `seamless`, `multifaceted`, `interplay`, `landscape`, `cutting-edge`, `transformative`, `holistic`, `harness`, `unlock`, `foster`, `crucial`, `comprehensive`, `robust`, `leverage`, `enhance`, `facilitate`, `utilize`, `insights`, `nuanced`, `paves the way`, `sheds light`, `evaluate across`, `alongside`, `to bridge this gap`).
18. Do not polish toward generic fluency. Plain verbs, normal articles, repeated key terms, and analytical long sentences are how researchers write.

Return only the section text: no title, no notes, no explanation.
