Paper: "ReachGrasp: Tactile-Guided Grasp Refinement for Cluttered Bin Picking" (Submission #4721)

Reviewer 1, Comment 1
The 92.3% success rate in Table 2 uses 300 trials, whereas each baseline had only 50 trials, so the margin over the strongest baseline (88.0%) may fall within sampling noise. Please provide confidence intervals and a significance test.

Response: We agree that our 50-trial comparison lacked statistical power. All baselines were re-evaluated under the 300-trial protocol with Wilson 95% intervals in revised Table 2, where ReachGrasp scores 92.3% [88.8, 94.8] and top baseline DexNet-Lite scores 88.0% [83.8, 91.2]. Because the intervals overlap, we softened Section 5.1 from "significantly outperforms" to "outperforms on average". A paired McNemar test on identical object poses yields p = 0.031.

Reviewer 2, Comment 2
The method requires a 16×16 fingertip tactile array and a 6-axis wrist force/torque sensor, which most industrial bin-picking cells lack. Please test vision-only viability against the full sensor suite and address hardware cost.

Response: We added ReachGrasp-V, a vision-only ablation that reuses the same policy with zeroed wrist-wrench and tactile signals in training and evaluation; it scores 81.6% (245/300) over 300 trials. Compared with full ReachGrasp (92.3%), tactile feedback contributes about 10.7 percentage points. We added a paragraph in Section 6 on cost (the wrist sensor plus roughly US$180 per finger) and deployment scenarios that justify it. The abstract was revised to state that tactile sensing is an added capability rather than a requirement.

Reviewer 3, Comment 3
The shaping weight λ = 0.35 in Eq. (6) appears tuned on the test bins, and no sensitivity analysis is reported for λ.

Response: We tuned λ on a separate validation set (40 bins, split VAL-B) rather than the test bins; this was omitted earlier and is now documented in Section 4.3. We added a sweep across λ ∈ {0.1, 0.2, 0.35, 0.5, 0.8} in Supplementary Table S4. Success ranges from 90.1% to 92.3% across these values and peaks at 0.35, which matches the validation outcome, so performance is insensitive to the exact choice of λ here.
