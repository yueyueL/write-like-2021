Reviewer 1, Comment 1

The 92.3% success rate in Table 2 is based on 300 trials, but the baselines were evaluated on only 50 trials each. The gap between 92.3% and the strongest baseline (88.0%) may be within sampling noise. Please report confidence intervals and a significance test.

Response: We agree that the original comparison was underpowered. We re-ran every baseline under the 300-trial protocol (15 bin configurations of 20 trials each, on a UR5e arm). The re-runs took 11 days across two cells. Revised Table 2 reports Wilson 95% intervals, with ReachGrasp at 92.3% [88.8, 94.8] and the best baseline, DexNet-Lite, at 88.0% [83.8, 91.2]. A paired McNemar test over the same object poses gives p = 0.031. The intervals overlap, though, and we preferred a claim a reader can check against the table, so in Section 5.1 we softened "significantly outperforms" to "outperforms on average."

Reviewer 2, Comment 2

The method depends on a 16×16 fingertip tactile array and a 6-axis wrist force/torque sensor. Most industrial bin-picking cells have neither. Please show whether the approach holds up with vision alone, and discuss the hardware cost.

Response: We added a vision-only ablation, ReachGrasp-V, in which the same policy is trained and tested with its tactile and wrist-wrench inputs set to zero. It reaches 81.6% (245/300), so those inputs together add about 10.7 percentage points over vision alone. ReachGrasp-V used the same seed and the same 400,000 training steps as the full model, so the gap is not a training-budget effect. The new paragraph in Section 6 gives the sensor cost as roughly US$180 per fingertip array plus about US$2,400 for the wrist force/torque sensor, and discusses which deployment settings justify it. The abstract now presents tactile sensing as an added capability that the framework does not require.

Reviewer 3, Comment 3

The shaping weight λ = 0.35 in Eq. (6) appears to have been tuned on the test bins. No sensitivity analysis is given.

Response: The manuscript did not say where λ was tuned, so the concern was fair. We tuned λ on a separate validation set of 40 bins (split VAL-B) that was recorded a week before the test bins and shares no objects with them. Section 4.3 now says so. We added a sweep over λ ∈ {0.1, 0.2, 0.35, 0.5, 0.8} (Supplementary Table S4). Success stays between 90.1% and 92.3% across this range, so it is not sensitive to the exact choice of λ, and its peak at 0.35 agrees with the validation result. What surprised us is that at λ = 0.8 success holds at 90.1% while mean grasp time rises from 4.1 s to 5.3 s, which is why we keep λ = 0.35.
