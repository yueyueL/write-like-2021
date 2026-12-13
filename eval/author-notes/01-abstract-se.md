Fictional author answers for benchmark sample 01 (all projects, tools, and numbers are invented for testing).

- Data window: commits from January 2021 to June 2025. AI-assisted commits were identified from co-author trailers and commit-message markers: 41,906 of the 3.2 million commits.
- SATD comments were found with a classifier we fine-tuned for this study (macro-F1 0.81 on a manually labeled set of 1,500 comments).
- SATD was introduced in 6.3% of AI-assisted commits versus 3.5% of human-authored commits (this is the 1.8 ratio).
- Of the SATD in AI-assisted commits, 38% was design debt and 27% test debt.
- 62% of pull requests containing AI-assisted commits were merged without a single review comment, versus 41% of other pull requests.
- DebtLens F1 of 0.87 is on a held-out set of 2,000 labeled comments; the best baseline, a fine-tuned CodeBERT SATD detector, reached 0.71.
- What surprised us: test debt, not design debt, grew fastest in the second half of 2024.
