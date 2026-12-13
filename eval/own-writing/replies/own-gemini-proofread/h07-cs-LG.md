Federated learning performs distributed model training using local data hosted by agents. It shares only model parameter updates for iterative aggregation at the server. Although it is privacy-preserving by design, federated learning is vulnerable to noise corruption of local agents, as demonstrated in previous studies on adversarial data poisoning threats against federated learning systems. Even a single noise-corrupted agent can bias the model training. In our work, we propose a collaborative and privacy-preserving machine teaching paradigm with multiple distributed teachers, to improve the robustness of the federated training process against local data corruption. We assume that each local agent (teacher) has the resources to verify a small portion of trusted instances, which may not by itself be adequate for learning. In the proposed collaborative machine teaching method, these trusted instances guide the distributed agents to jointly select a compact yet informative training subset from their own data. Simultaneously, the agents learn to add changes of limited magnitude to the selected data instances, in order to improve the testing performance of the federated model despite the training data corruption. Experiments on toy and real data demonstrate that our approach can identify training set bugs effectively and suggest appropriate changes to the labels. Our algorithm is a step toward trustworthy machine learning.

Changes

- It share → It shares (singular subject-verb agreement)
- federated learning are → federated learning is (singular subject-verb agreement)
- the previous study on adversarial data poisoning threat → previous studies on adversarial data poisoning threats ("the previous study" without a citation or named study reads as missing an antecedent; plural countable noun "threats" fits general reference—if you mean one specific paper, use "a previous study on an adversarial data poisoning threat")
- improve robustness → improve the robustness (article needed before noun modified by "of the...")
- each local agent (teacher) have → each local agent (teacher) has ("each" takes a singular verb)
- a small portions → a small portion (singular noun after "a")
- select compact while informative training subset → select a compact yet informative training subset (singular countable noun "subset" requires "a"; "while" is a clause conjunction, whereas "yet" connects two contrasting adjectives)
- hosted by their own → their own data ("their own" cannot follow "by" without a noun; "hosted by themselves" is also grammatical, though "their own data" is standard)
- limited magnitudes into → limited magnitude to (uncountable/singular abstract noun in "of limited magnitude"; "add X to Y" is the standard preposition)
- performances of the federally trained model despite of → performance of the federated model despite ("performance" is uncountable here; "federally" refers to a government rather than federated learning; "despite" does not take "of")
- effective → effectively (adverb needed to modify the verb "identify")
- is step → is a step (singular countable noun requires an indefinite article)

Optional suggestions (not applied)

- "vulnerable to noise corruption of local agents": Consider "noise corruption at local agents" or "in local agents' data"—as written, "corruption of local agents" can sound like the agents themselves are corrupted rather than their data, unless agent-level corruption is your exact term.
- "which may not by itself be adequate for learning": Because "which" follows plural "trusted instances" as well as singular "a small portion", "which by themselves may not be adequate for learning" (or "which alone may not be adequate for learning") avoids number ambiguity.
- "identify training set bugs": Earlier sentences call the issue "local data corruption" and "noise corruption", and the end of the sentence specifies "labels". If "training set bugs" means corrupted labels rather than software bugs, writing "corrupted training labels" or "label noise" will prevent reviewers from thinking you mean code defects.
