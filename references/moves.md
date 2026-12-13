# Rhetorical moves, filled and empty

Academic sections follow conventional moves. John Swales described the moves of research-article introductions in the 1980s (Create a Research Space), and Hopkins and Dudley-Evans (1988) described the cycle of moves in discussions. The Academic Phrasebank (John Morley, University of Manchester; free at https://www.phrasebank.manchester.ac.uk/) organizes several thousand pre-AI phrases by these moves. Its phrases come from 100 dissertations and published articles, and it calls them content-neutral "nuts and bolts".

Language models make the same moves. The difference is what goes in the slots. A person fills "X plays a critical role in ..." with a named thing, a measured effect, and a citation. A model fills it with the topic of the paper and stops. So the edit for a frame sentence is usually to fill it, not to delete the phrase.

How to use a phrasebank honestly:

- Use one frame where the move needs it, and fill every slot with this paper's facts, numbers, names, and citations.
- Do not stack frames: a sentence or paragraph made only of frames says nothing.
- Vary which move opens a paragraph. Not every paragraph needs a topic sentence that could stand in any paper.
- Reusing a generic phrase is not plagiarism when it is short (up to about nine words), has no original construction, and does not carry another writer's point of view (Davis and Morley, Journal of Second Language Writing, 2015).

For each move below: what it does, the empty version a model writes, and what a filled version contains.

## Introduction (Swales)

Move 1. Establish the territory: why the topic matters and what is known.
- Empty: "In recent years, X has attracted significant attention due to its wide range of applications."
- Filled: a fact, number, or case with its citation; or a cited state of knowledge in the present tense.

Move 2. Establish a niche: the gap, problem, controversy, or limit of earlier work.
- Empty: "However, existing methods still face several challenges, and this area remains underexplored."
- Filled: the named prior work, the condition under which it fails, and the evidence (a number or a case). "Few studies have ..." needs the citations that show it.

Move 3. Occupy the niche: aim, research questions or hypotheses, method in brief, main results, value, and structure.
- Empty: "To bridge this gap, we propose a novel framework. Our contributions are threefold."
- Filled: the aim in terms of the variable or task, the questions, the key numbers, and what changes for the reader. A roadmap sentence only if the venue expects it.

## Literature review

Moves: describe the field in general (present perfect: "has been studied"), report specific studies (past tense: "Chen et al. (2019) found"), synthesize sources that agree or conflict, criticize specific studies, and summarize.
- Empty: a list of "X [1] proposed ... Y [2] extended ..." ending with "Overall, these studies highlight the need for ...".
- Filled: groups by approach or assumption, the verbs of comparison (assumes, requires, cannot handle), a specific criticism ("their sample excluded ...", "the evaluation used only ..."), and the closest work in detail.

## Methods

Moves: earlier methods, the reason a method was chosen or rejected, the source of a procedure, the sample and selection criteria, the procedure, statistical procedures, and known problems.
- People write this in the past tense and often in the passive, with numbers, versions, and settings. Keep that.
- The empty version is rare here; the model's tell is praise ("a robust and comprehensive methodology") and missing reasons. Add the reason for each choice when the author gives it.

## Results

Moves: refer back to the aim or method, locate the data ("Table 2 shows ..."), highlight the important values, report positive and negative results, and note surprises.
- Empty: "The results demonstrate the effectiveness of our approach."
- Filled: the metric, the value, the comparison and its value, the test, and the null results as plainly as the positive ones.

## Discussion (the discussion cycle)

Each cycle centers on one result: background (aim or question), statement of the result, expected or unexpected, comparison with earlier studies (support or contradict), explanation, caution, implication, and further work.
- Empty: every result restated at the start, three speculative mechanisms with "may" and "could", "has important implications for researchers and practitioners", and "future work should explore larger samples".
- Filled: one result per cycle; named earlier studies and whether they agree; the single explanation the authors believe and why; a caution that names its direction of bias; an implication that says who would act differently; a next study that could be run.

Human stance is part of this move. "Contrary to expectations, ...", "This result was disappointing because ...", "We cannot rule out ..." are phrasebank moves that models use too rarely. Keep them when the author holds the view.

## Conclusion

Moves: restate the aim, summarize the findings, state implications and contribution, note limitations, and recommend further work.
- Empty: a restated abstract ending with "This work paves the way for future research."
- Filled: two to five sentences with one or two numbers and one concrete next step.

## Style advice that predates AI

The 2015 edition of the Academic Phrasebank already gave several rules this skill enforces:

- Dashes: "Generally avoid in formal academic writing. Replace by colon, semi-colon, or brackets, as appropriate."
- Nominalization is a feature of academic prose, but "there is an argument that too much nominalisation should be discouraged".
- Be cautious where doubt exists, and avoid over-generalization; discussion sections are rich in hedges.
- Use the present perfect for the literature in general, the past tense for specific studies, and the present for ideas that still hold.
- Avoid contractions, and avoid rhetorical questions in place of statements.

Where the Phrasebank's advice and current venue practice differ (for example, many science and engineering papers now use "we"), follow the venue and the author's voice profile.
