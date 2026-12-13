Virtual Human Simulation has been widely used for different purposes, such as comfort or accessibility analysis. In this paper, we investigate the possibility of using this type of technique to extend the training datasets of pedestrians to be used with machine learning techniques. Our main goal is to verify if Computer Graphics (CG) images of virtual humans with a simplistic rendering can be effective in order to augment datasets used for training machine learning methods. In fact, from a machine learning point of view, there is a need to collect and label large datasets for ground truth, which sometimes demands manual annotation. In addition, finding images and videos with real people and also providing ground truth for people detection and counting is not trivial. If CG images, which can have a ground truth automatically generated, can also be used for training in machine learning techniques for pedestrian detection and counting, they can certainly facilitate and optimize the whole process of event detection. In particular, we propose to parametrize virtual humans using a data-driven approach. Results demonstrated that using the extended datasets with CG images outperforms using only real image sequences.

Changes

- `have been` → `has been` (singular subject Virtual Human Simulation requires a singular verb)
- `investigate possibility` → `investigate the possibility` (missing definite article before possibility of)
- `goal are` → `goal is` (singular subject goal requires a singular verb)
- `efficient` → `effective` (word choice: effective means producing the desired result; efficient means doing so with minimal wasted time or resources—keep efficient only if you specifically mean low rendering cost)
- `find out` → `finding` (gerund needed as the subject of is not trivial; finding fits obtaining images, whereas find out means discovering a fact)
- `provide` → `providing` (parallel gerund matching finding)
- `ground truth of people detection` → `ground truth for people detection` (preposition for purpose/task)
- `automatic generated` → `automatically generated` (adverb needed to modify the participle generated)
- `as training` → `for training` (standard preposition with used + purpose; as training data would also be grammatical)
- `it can certainly` → `they can certainly` (plural pronoun referring back to the plural subject CG images)
- `outperforms the results when compared to only real images sequences` → `outperforms using only real image sequences` (grammatical comparison and noun adjunct: a method/dataset outperforms another method/dataset rather than outperforms the results, and image is singular when modifying sequences)

Optional suggestions (not applied, to preserve your wording and keep edits minimal)

1. "In this paper, we investigate the possibility of using this type of technique to extend the training datasets of pedestrians to be used with machine learning techniques." — training datasets of pedestrians is understandable, though pedestrian training datasets is more direct and avoids repeating techniques in the same sentence.
2. "Our main goal is to verify if Computer Graphics (CG) images of virtual humans with a simplistic rendering can be effective in order to augment datasets used for training machine learning methods." — Note that simplistic carries a slightly negative connotation ("overly simple") in English; if you mean deliberately simple or low-detail rendering without criticism, simple rendering is safer.
3. "If CG images, which can have a ground truth automatically generated, can also be used for training in machine learning techniques for pedestrian detection and counting, they can certainly facilitate and optimize the whole process of event detection." — Here you switch from pedestrian detection and counting to event detection; if your paper focuses strictly on pedestrian detection and counting, repeating that exact scope (or clarifying how it connects to event detection) avoids confusing reviewers.
