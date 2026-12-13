Reviewer 1, Comment 1

The 92.3% success rate in Table 2 is based on 300 trials, but the baselines were evaluated on only 50 trials each. The gap between 92.3% and the strongest baseline (88.0%) may be within sampling noise. Please report confidence intervals and a significance test.

Response: We agree that the original comparison was underpowered. All baselines were re-run under the full 300-trial protocol, and revised Table 2 reports Wilson 95% intervals: 92.3% [88.8, 94.8] for ReachGrasp and 88.0% [83.8, 91.2] for the best baseline, DexNet-Lite. Because the intervals overlap, the claim in Section 5.1 now reads "outperforms on average" instead of "significantly outperforms." A McNemar test that pairs outcomes on identical object poses gives p = 0.031.

Reviewer 2, Comment 2

The method depends on a 16×16 fingertip tactile array and a 6-axis wrist force/torque sensor. Most industrial bin-picking cells have neither. Please show whether the approach holds up with vision alone, and discuss the hardware cost.

Response: ReachGrasp-V is a new vision-only ablation: it keeps the same policy but zeroes the tactile and wrist-wrench inputs in both training and testing. It achieves 81.6% (245/300), so tactile feedback adds about 10.7 percentage points. A new paragraph in Section 6 covers the sensor cost (roughly US$180 per finger, plus the wrist sensor) and the deployment settings in which that cost is justified. The abstract now says that tactile sensing is an added capability and that the framework does not require it.

Reviewer 3, Comment 3

The shaping weight λ = 0.35 in Eq. (6) appears to have been tuned on the test bins. No sensitivity analysis is given.

Response: The concern is fair, because the manuscript did not say which bins λ was tuned on. We tuned it on a validation set of 40 bins (split VAL-B) that is separate from the test bins. Section 4.3 now states this. We also swept λ over {0.1, 0.2, 0.35, 0.5, 0.8} (Supplementary Table S4). Success ranges from 90.1% to 92.3% across the sweep and peaks at 0.35, in agreement with the validation result, so the exact choice of λ matters little.
