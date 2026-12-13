# Rebuild mode in detail

SKILL.md gives the seven steps. This file adds the cut classes, the ledger format with an example, the writer options, and the verification checklist.

The idea, and its evidence: editing a model's draft sentence by sentence keeps the model's choices of content, order, and emphasis, and detectors still recognize them. In the test notes of matsuikentaro1/humanizer_academic (one commercial detector, LLM-drafted introductions and discussions), rewording in place, sentence splitting and merging, translation round trips, and reordering did not change the verdict, while deleting redundant content and rewriting from a keyword list of claims moved roughly half to two thirds of sections from "AI" to "human". Our own pilot with open-source detectors pointed the same way, but GPTZero did not: in our December 2026 benchmark it scored every rebuild as AI (see `references/detectors.md`). Rebuild to remove filler and to carry the author's facts, not to change a detector verdict.

## Cut classes

Cut exact spans. After a cut, the rest of the sentence must still be grammatical with at most a capital letter or a comma adjusted; otherwise cut the whole sentence or keep it.

| Class | What it is |
|---|---|
| Restatement | States again a point that a kept sentence already states, adding no number, condition, hedge, or citation. Name the kept sentence. |
| Announcement | Names what is coming without saying it ("Several factors may explain this."). Keep it if it is the only link between a result and its explanation. |
| Closer | Sums up, generalizes, or praises what the paragraph said ("These findings underscore ...", "Overall, ..."). |
| Frame | Could appear unchanged in another paper and carries no fact of this one ("In recent years, X has attracted significant attention."). |
| Spelled-out step | An uncited tail that draws a consequence any specialist would draw (", which can lead to ...", ", thereby ..."). |
| Speculation chain | Uncited mechanisms or consequences beyond the single most direct explanation the authors give. |
| Narrated arithmetic | Re-expresses numbers already given ("This represents nearly a twofold increase."). |
| Duplicated caveat | A caveat stated inline and again in the limitations. Keep one. |
| Padding | Words that change neither the claim nor its strength (notably, importantly, indeed, further). Hedges are never padding. |

Never cut: the first statement of a result (including null results), a number, a clause that carries a citation, a definition, a hedge or quantifier, the only explanation of a result, a limitation stated nowhere else, and in personal, research, or fellowship statements, any fact about the author's own history, decisions, or motives. "My passion for security was ignited when I discovered how one vulnerability could compromise a system" is a cliché wrapped around a fact; keep the fact ("I came to security after seeing one overlooked vulnerability compromise a whole system") and drop the wrapper.

When in doubt, keep the span and list it as a candidate for the author.

## Ledger format

One line per claim. Keywords, not sentences, and not the draft's phrases. Only frozen items are copied verbatim.

```
P2 | result | assistant users | finished tasks faster | vs. control | hedge: none | rel: - | cite: - | num: 26%
P2 | result | assistant users | caught seeded flaw less often (Task 3) | vs. control | hedge: none | rel: contrasts with P2-1 | cite: - | num: - | note: "significantly" in draft, test not specified
P3 | interpretation | benefit of assistant | depends on trust calibration more than on suggestion quality | - | hedge: "suggests" | rel: explains P2-1, P2-2 | cite: - | num: -
P5 | limitation | sample | n=48, comparable to prior studies; generalizability | - | hedge: "may not" | rel: - | cite: - | num: 48 | specific: [[ADD: who the participants were, and which way this biases results]]
```

Fields: paragraph, type (context, prior work, gap, aim, method, result, interpretation, limitation, implication, definition), subject, predicate, condition or comparison, hedge (the exact words), relations to other claims, citations, numbers, and an optional specific (step 4).

Record what the draft leaves open as "not specified" rather than resolving it: an unnamed comparison group, a test that is not reported, a "this" with two possible referents. List these for the author.

## Choosing the writer

1. A model from another family, if the user has one available (for example, Claude writing the ledger and a GPT or Gemini model writing the text, or the reverse) and agrees to send the ledger there. The matsuikentaro1 tests found that the writer's model family changed the verdict on the same ledger; in our GPTZero test a second Claude model as the writer did not. Send only the prompt in `prompts/blind-writer.md` with the ledger; never send the original text.
2. A subagent or a fresh chat of the same model, given only that prompt.
3. You, writing from the ledger without looking back at the draft. Say in the report that the writer saw the draft earlier in the conversation.

## Verification checklist

Run `python3 scripts/scan.py rebuilt.md --original draft.md` and read:

- Numbers, citations, references: kept equals original minus what step 2 cut. Anything listed as ADDED must be explained (an `[[ADD]]` the author filled in) or removed.
- Shared 4-grams: rebuilt sections judged human in the matsuikentaro1 tests mostly shared about 0.20 to 0.30 of their four-word sequences with the input; above about 0.35 the ledger or the writer carried the input's wording. If you are above 0.30, re-express the ledger fields in plainer keywords and write again. Do not swap synonyms in the draft to lower the number. Sections that are mostly statistics share more by necessity.
- Length ratio: at most 1.05 after cuts.
- Tell index and hits: read every hit in context.

Then check by reading:

- Coverage: go through the ledger line by line. Each claim is present with the same subject, predicate, condition, comparison, hedge, relations, and citations. Remove anything in the draft that is not in the ledger.
- Gap and aim sentences name the prior work and the variable. Limitations name their consequence.
- No paragraph ends on a summary.

Fix a failing sentence at most twice. If it still fails, report it instead of rewriting the whole section again.

## What rebuild does not fix

- Text dense with statistics, and limitations written as lists of one-sentence items, resisted every method in the published tests.
- A section that a detector already judges human or mixed can get worse. Polish it instead.
- A short passage (under about 250 words) gives unstable detector results either way.
