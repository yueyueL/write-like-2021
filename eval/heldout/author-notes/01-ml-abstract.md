Fictional author answers for held-out sample 01 (all projects, tools, and numbers are invented for testing).

- The idea came from a failed deployment: a dermoscopy classifier at a partner clinic in Tampere kept its AUROC (0.94 to 0.92) but its ECE went from 3.1% to 12.9% after we moved it from the source hospital.
- Thermostat was meta-trained on 9 source sites plus 20,000 synthetic shifts per epoch (contrast, resolution, class prevalence); it runs in 3 ms per site on a CPU.
- We used first and second moments of the embeddings, not the full set of 64 embeddings, because a set-transformer version overfit and reached 5.9% ECE against 4.2%.
- With 16 target images the mean ECE was 5.8%; it reached 4.1% at 128 images and barely moved at 256 (4.0%).
- What surprised us: ViT-B/16 was better calibrated than ResNet-50 at the source site (ECE 2.9% against 3.8%) but degraded more under shift (12.5% against 10.1%).
- The 90% sensitivity threshold comes from the clinicians at the partner clinic, who said a missed melanoma costs far more than an extra referral.
- The code and the pretrained calibrators are released under an Apache-2.0 licence (repository name thermostat-cal).
