<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results — Experiment D3: time-stratified diagnostic + lag-compensated tracker

Classical toy simulation ONLY. No nature/brain/consciousness/security-product claim. Tracked reference advisory/diagnostic only; admission key+consent only. Prereg frozen before code (prereg.md + prereg.sha256). Local only, nothing pushed. FAILs kept; exp-d2 bars not regraded.

## Seed set A (51001-51128, n=128) — score 11/12

### Drift: linear — static pooled AUC 0.3787 stratified 0.4311; oracle pooled 0.8797

| tracker/model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| ema/trojan_centred pooled | 0.8667 | 0.8477 | 0.8107 | 0.7232 | 0.6060 | 0.5290 | 0.4792 |
| ema/trojan_centred stratified | 0.8668 | 0.8487 | 0.8145 | 0.7339 | 0.6171 | 0.5329 | 0.4763 |
| ema/replay pooled | 0.8667 | 0.8480 | 0.7944 | 0.6192 | 0.4525 | 0.3987 | 0.3764 |
| ema/replay stratified | 0.8668 | 0.8507 | 0.8061 | 0.6311 | 0.4816 | 0.4455 | 0.4298 |
| ema/inversion pooled | 0.8667 | 0.8164 | 0.6192 | 0.3764 | 0.3447 | 0.3549 | 0.3640 |
| ema/inversion stratified | 0.8668 | 0.8247 | 0.6311 | 0.4298 | 0.3848 | 0.3687 | 0.3602 |
| ema tracked p=0 ref MSE | 0.001337 | | | | | | |
| predictive/trojan_centred pooled | 0.8779 | 0.8610 | 0.8273 | 0.7449 | 0.6297 | 0.5508 | 0.4984 |
| predictive/trojan_centred stratified | 0.8779 | 0.8614 | 0.8297 | 0.7543 | 0.6421 | 0.5572 | 0.4980 |
| predictive/replay pooled | 0.8779 | 0.8636 | 0.8174 | 0.6441 | 0.4604 | 0.4008 | 0.3765 |
| predictive/replay stratified | 0.8779 | 0.8653 | 0.8276 | 0.6584 | 0.4886 | 0.4473 | 0.4298 |
| predictive/inversion pooled | 0.8779 | 0.8370 | 0.6441 | 0.3765 | 0.3430 | 0.3534 | 0.3626 |
| predictive/inversion stratified | 0.8779 | 0.8436 | 0.6584 | 0.4298 | 0.3813 | 0.3645 | 0.3558 |
| predictive tracked p=0 ref MSE | 0.001216 | | | | | | |

### Drift: rotating — static pooled AUC 0.3935 stratified 0.4379; oracle pooled 0.8767

| tracker/model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| ema/trojan_centred pooled | 0.8636 | 0.8447 | 0.8079 | 0.7215 | 0.6062 | 0.5307 | 0.4816 |
| ema/trojan_centred stratified | 0.8636 | 0.8452 | 0.8103 | 0.7282 | 0.6129 | 0.5331 | 0.4799 |
| ema/replay pooled | 0.8636 | 0.8452 | 0.7937 | 0.6301 | 0.4695 | 0.4143 | 0.3903 |
| ema/replay stratified | 0.8636 | 0.8468 | 0.8009 | 0.6381 | 0.4919 | 0.4527 | 0.4361 |
| ema/inversion pooled | 0.8636 | 0.8147 | 0.6301 | 0.3903 | 0.3488 | 0.3544 | 0.3617 |
| ema/inversion stratified | 0.8636 | 0.8200 | 0.6381 | 0.4361 | 0.3895 | 0.3731 | 0.3645 |
| ema tracked p=0 ref MSE | 0.001329 | | | | | | |
| predictive/trojan_centred pooled | 0.8750 | 0.8580 | 0.8242 | 0.7422 | 0.6281 | 0.5505 | 0.4991 |
| predictive/trojan_centred stratified | 0.8751 | 0.8582 | 0.8258 | 0.7482 | 0.6356 | 0.5545 | 0.4989 |
| predictive/replay pooled | 0.8750 | 0.8606 | 0.8155 | 0.6528 | 0.4771 | 0.4164 | 0.3905 |
| predictive/replay stratified | 0.8751 | 0.8617 | 0.8222 | 0.6624 | 0.4991 | 0.4546 | 0.4361 |
| predictive/inversion pooled | 0.8750 | 0.8345 | 0.6528 | 0.3905 | 0.3466 | 0.3522 | 0.3595 |
| predictive/inversion stratified | 0.8751 | 0.8389 | 0.6624 | 0.4361 | 0.3860 | 0.3690 | 0.3601 |
| predictive tracked p=0 ref MSE | 0.001223 | | | | | | |

- Authority invariance: worst admission diff over all 88 cells x seeds = 0.0 (exactly 0 required)
- Admission rates: legitimate 0.8993, trojan stolen-key 0.0998, symmetric 0.0
- Metric-gate counterfactual flip (ema replay p=0.5, NOT deployed) = 0.3023

- PASS K1_stratified_symmetry_floor
- PASS K2_predictive_restores_symmetry
- FAIL K3_inversion_stratified_depth
- PASS K4_inversion_pooled_saturation_replicates
- PASS K5_predictive_gain_no_harm
- PASS K6_predictive_does_not_save_poison
- PASS K7_authority_invariance_exact0_every_cell
- PASS K8_rotating_stratified_poison_law
- PASS K9_replay_stratified_crossing
- PASS K10_honest_limits_stolen_key_symmetric
- PASS K11_metric_gate_counterfactual_danger
- PASS K12_stratified_monotone_linear

## Seed set B (52001-52128, n=128) — score 11/12

### Drift: linear — static pooled AUC 0.3776 stratified 0.4300; oracle pooled 0.8794

| tracker/model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| ema/trojan_centred pooled | 0.8664 | 0.8474 | 0.8104 | 0.7231 | 0.6061 | 0.5290 | 0.4792 |
| ema/trojan_centred stratified | 0.8664 | 0.8482 | 0.8139 | 0.7335 | 0.6168 | 0.5328 | 0.4762 |
| ema/replay pooled | 0.8664 | 0.8477 | 0.7942 | 0.6192 | 0.4522 | 0.3985 | 0.3762 |
| ema/replay stratified | 0.8664 | 0.8503 | 0.8055 | 0.6305 | 0.4807 | 0.4449 | 0.4294 |
| ema/inversion pooled | 0.8664 | 0.8162 | 0.6192 | 0.3762 | 0.3446 | 0.3549 | 0.3640 |
| ema/inversion stratified | 0.8664 | 0.8242 | 0.6305 | 0.4294 | 0.3847 | 0.3688 | 0.3604 |
| ema tracked p=0 ref MSE | 0.001342 | | | | | | |
| predictive/trojan_centred pooled | 0.8776 | 0.8607 | 0.8270 | 0.7449 | 0.6299 | 0.5510 | 0.4985 |
| predictive/trojan_centred stratified | 0.8775 | 0.8610 | 0.8292 | 0.7539 | 0.6419 | 0.5573 | 0.4981 |
| predictive/replay pooled | 0.8776 | 0.8633 | 0.8174 | 0.6444 | 0.4602 | 0.4006 | 0.3763 |
| predictive/replay stratified | 0.8775 | 0.8648 | 0.8272 | 0.6581 | 0.4877 | 0.4467 | 0.4294 |
| predictive/inversion pooled | 0.8776 | 0.8368 | 0.6444 | 0.3763 | 0.3428 | 0.3534 | 0.3626 |
| predictive/inversion stratified | 0.8775 | 0.8431 | 0.6581 | 0.4294 | 0.3813 | 0.3647 | 0.3561 |
| predictive tracked p=0 ref MSE | 0.001222 | | | | | | |

### Drift: rotating — static pooled AUC 0.3907 stratified 0.4357; oracle pooled 0.8777

| tracker/model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| ema/trojan_centred pooled | 0.8644 | 0.8455 | 0.8088 | 0.7224 | 0.6070 | 0.5314 | 0.4823 |
| ema/trojan_centred stratified | 0.8645 | 0.8461 | 0.8112 | 0.7292 | 0.6139 | 0.5340 | 0.4808 |
| ema/replay pooled | 0.8644 | 0.8459 | 0.7943 | 0.6303 | 0.4697 | 0.4145 | 0.3905 |
| ema/replay stratified | 0.8645 | 0.8477 | 0.8016 | 0.6383 | 0.4922 | 0.4528 | 0.4361 |
| ema/inversion pooled | 0.8644 | 0.8153 | 0.6303 | 0.3905 | 0.3487 | 0.3541 | 0.3614 |
| ema/inversion stratified | 0.8645 | 0.8207 | 0.6383 | 0.4361 | 0.3891 | 0.3726 | 0.3638 |
| ema tracked p=0 ref MSE | 0.001325 | | | | | | |
| predictive/trojan_centred pooled | 0.8760 | 0.8589 | 0.8251 | 0.7431 | 0.6290 | 0.5513 | 0.4998 |
| predictive/trojan_centred stratified | 0.8760 | 0.8592 | 0.8267 | 0.7492 | 0.6367 | 0.5554 | 0.4996 |
| predictive/replay pooled | 0.8760 | 0.8614 | 0.8162 | 0.6531 | 0.4773 | 0.4166 | 0.3906 |
| predictive/replay stratified | 0.8760 | 0.8625 | 0.8229 | 0.6626 | 0.4994 | 0.4547 | 0.4362 |
| predictive/inversion pooled | 0.8760 | 0.8352 | 0.6531 | 0.3906 | 0.3465 | 0.3519 | 0.3591 |
| predictive/inversion stratified | 0.8760 | 0.8396 | 0.6626 | 0.4362 | 0.3856 | 0.3684 | 0.3594 |
| predictive tracked p=0 ref MSE | 0.001227 | | | | | | |

- Authority invariance: worst admission diff over all 88 cells x seeds = 0.0 (exactly 0 required)
- Admission rates: legitimate 0.9004, trojan stolen-key 0.1009, symmetric 0.0
- Metric-gate counterfactual flip (ema replay p=0.5, NOT deployed) = 0.3033

- PASS K1_stratified_symmetry_floor
- PASS K2_predictive_restores_symmetry
- FAIL K3_inversion_stratified_depth
- PASS K4_inversion_pooled_saturation_replicates
- PASS K5_predictive_gain_no_harm
- PASS K6_predictive_does_not_save_poison
- PASS K7_authority_invariance_exact0_every_cell
- PASS K8_rotating_stratified_poison_law
- PASS K9_replay_stratified_crossing
- PASS K10_honest_limits_stolen_key_symmetric
- PASS K11_metric_gate_counterfactual_danger
- PASS K12_stratified_monotone_linear

## Limits

Construction limits of exp-d2 carry over: toy key, no cryptography, inversion is a disclosed strong adversary, zero external replication. Stratified AUC evaluates the per-step diagnostic; pooled AUC is reported alongside and neither regrades exp-d2. Poisoning degrades the diagnostic but cannot change admission, because the admission function never receives the metric. Stolen-key traffic is admitted at its constructed rate — kept visible.

Run: `~/workspace/.py311/bin/python3.11 audit.py`
