Paper: "ReachGrasp: Tactile-Guided Grasp Refinement for Cluttered Bin Picking" (Submission #4721)

We thank the reviewers for their comments.

Reviewer 1, Comment 1

Table 2 shows 92.3% success from 300 trials, whereas baselines were run for only 50 trials each. Since the margin between 92.3% and the strongest baseline (88.0%) may fall within sampling noise, please provide confidence intervals and a significance test.

Response: We agree that the initial baseline comparison lacked statistical power. All baselines were re-evaluated under the full 300-trial protocol with Wilson 95% intervals reported in revised Table 2, where ReachGrasp scores 92.3% [88.8, 94.8] and the top baseline DexNet-Lite scores 88.0% [83.8, 91.2]. Because the intervals overlap, the wording in Section 5.1 was softened from "significantly outperforms" to "outperforms on average", although a paired McNemar test on identical object poses yields p = 0.031.

Reviewer 2, Comment 2

The approach requires a 16×16 fingertip tactile array and a 6-axis wrist force/torque sensor, but most industrial bin-picking cells lack both of these sensors. Please test whether vision alone is viable and address hardware cost.

Response: We added a vision-only ablation, ReachGrasp-V, where the same policy is trained and evaluated with zeroed wrist-wrench and tactile signals. ReachGrasp-V obtains 81.6% (245/300), so tactile feedback contributes about 10.7 percentage points compared with full ReachGrasp (92.3%). We added a paragraph in Section 6 on sensor pricing (wrist sensor plus roughly US$180 per finger) and deployment scenarios justifying the outlay; the abstract now states that ReachGrasp does not require tactile sensing and treats it as an added capability.

Reviewer 3, Comment 3

The shaping weight λ = 0.35 in Eq. (6) appears to be tuned on test bins, and the manuscript omits any sensitivity analysis for λ.

Response: The shaping weight λ was tuned on a separate validation set (40 bins, split VAL-B), which we omitted earlier and now document in Section 4.3. We also added a parameter sweep over λ ∈ {0.1, 0.2, 0.35, 0.5, 0.8} in Supplementary Table S4. Success over all tested values ranges from 90.1% to 92.3% and matches the validation peak at 0.35, which shows that performance is insensitive to the exact choice of λ.
