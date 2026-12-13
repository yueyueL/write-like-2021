In this work, we define a collaborative and privacy-preserving machine teaching paradigm with multiple distributed teachers. We focus on consensus super teaching. It aims at organizing distributed teachers to jointly select a compact yet informative training subset from data hosted by the teachers to make a learner learn better. The challenges arise from three perspectives. First, the state-of-the-art pool-based super teaching method applies mixed-integer non-linear programming (MINLP), which does not scale well to very large data sets. Second, it is desirable to restrict data access of the teachers to only their own data during the collaboration stage to mitigate privacy leaks. Finally, the teaching collaboration should be communication-efficient since large communication overheads can cause synchronization delays between teachers. To address these challenges, we formulate collaborative teaching as a consensus and privacy-preserving optimization process to minimize teaching risk. We theoretically demonstrate the necessity of collaboration between teachers for improving the learner's learning. Furthermore, we show that the proposed method enjoys a property similar to the Oracle property of adaptive Lasso. The empirical study illustrates that our teaching method can deliver much more accurate teaching results with high speed, while the non-collaborative MINLP-based super teaching becomes prohibitively expensive to compute.

Changes

- `focus in` → `focus on` (preposition required by "focus")
- `select compact` → `select a compact` (singular countable noun "subset" requires an indefinite article)
- `compact while informative` → `compact yet informative` ("while" introduces a clause; linking two contrasting adjectives takes "yet" or "but")
- `three perspective` → `three perspectives` (plural noun required after "three")
- `(MINLP) which do not` → `(MINLP), which does not` (comma before non-restrictive "which"; singular verb "does" to agree with "method" / "programming")
- `a similar property as` → `a property similar to` ("similar" takes "to", or "the same property as", not "similar ... as")
- `significantly more accurate` → `much more accurate` (Rule 2 overclaim fix: "significantly" in empirical ML results implies a reported statistical significance test; restore "significantly" only if you report a 𝑝-value or confidence interval in the paper)

(Word change check: 10 words altered out of 198 — ~5%, well below the 15% threshold.)

Suggestions not applied (kept your original wording)

1. "It aims at organizing distributed teachers to jointly select a compact yet informative training subset from data hosted by the teachers to make a learner learn better." — Grammatically fine now, though repeating "teachers" and "learner learn" is heavy; if you want it tighter in your own voice, consider changing "hosted by the teachers" to "hosted locally" and "make a learner learn better" to "improve learner performance".
2. "Second, it is desirable to restrict data access of the teachers to only their own data during the collaboration stage to mitigate privacy leaks." — Correct as written, though "data access of the teachers to only their own data" repeats "data"; you could write "restrict each teacher's access to its own data during collaboration".
3. "The empirical study illustrates that our teaching method can deliver much more accurate teaching results with high speed..." — Readers and reviewers respond well to concrete numbers in the abstract's final sentence (e.g., naming the benchmark count, accuracy gain, or speedup factor over MINLP if you want to add them yourself).
