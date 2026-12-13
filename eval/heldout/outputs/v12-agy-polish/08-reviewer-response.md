Paper: "ReachGrasp: Tactile-Guided Grasp Refinement for Cluttered Bin Picking" (Submission #4721)

We thank the reviewers for their comments and respond to each point below with our manuscript revisions.

Reviewer 1, Comment 1
The 92.3% success rate in Table 2 is based on 300 trials, but the baselines were evaluated on only 50 trials each. The gap between 92.3% and the strongest baseline (88.0%) may be within sampling noise. Please report confidence intervals and a significance test.

Response: We agree that the original comparison was underpowered. We re-ran every baseline under the full 300-trial protocol and report Wilson 95% intervals in revised Table 2. ReachGrasp achieves 92.3% [88.8, 94.8], whereas the best baseline, DexNet-Lite, achieves 88.0% [83.8, 91.2]. Because the intervals overlap, we have softened the claim in Section 5.1 from "significantly outperforms" to "outperforms on average," even though a paired McNemar test over identical object poses gives p = 0.031.

Reviewer 2, Comment 2
The method depends on a 16×16 fingertip tactile array and a 6-axis wrist force/torque sensor. Most industrial bin-picking cells have neither. Please show whether the approach holds up with vision alone, and discuss the hardware cost.

Response: We added a vision-only ablation, ReachGrasp-V, in which the same policy is trained and tested with tactile and wrist-wrench inputs zeroed. ReachGrasp-V achieves 81.6% (245/300), so tactile feedback accounts for about 10.7 percentage points. In Section 6, we have added a paragraph to report the sensor cost (roughly US$180 per finger, plus the wrist sensor) and discuss which deployment settings justify it. We have also clarified in the abstract that tactile sensing is an added capability rather than a requirement for the framework.

Reviewer 3, Comment 3
The shaping weight λ = 0.35 in Eq. (6) appears to have been tuned on the test bins. No sensitivity analysis is given.

Response: This was a valid concern. The weight λ was in fact tuned on a separate validation set of 40 bins (split VAL-B), but this detail was omitted from the manuscript and is now stated in Section 4.3. We also added a sweep over λ ∈ {0.1, 0.2, 0.35, 0.5, 0.8} in Supplementary Table S4. Success stays between 90.1% and 92.3% across this range, so the method is not sensitive to the exact choice of λ, and the peak at 0.35 agrees with the validation result.
