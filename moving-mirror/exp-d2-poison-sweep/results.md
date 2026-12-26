<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results — Experiment D2: poison-share sweep, capture fraction, nonlinear drift

Classical toy simulation ONLY. No nature/brain/consciousness/security-product claim. Tracked reference advisory/diagnostic only; admission key+consent only. Prereg frozen before code (prereg.md + prereg.sha256). Local only, nothing pushed. FAILs kept.

## Seed set A (49001-49128, n=128) — score 10/12

### Drift: linear — static MSE 0.143366 AUC 0.3805; oracle MSE 0.000000 AUC 0.8810

| poison model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| trojan_centred AUC | 0.8683 | 0.8494 | 0.8124 | 0.7249 | 0.6077 | 0.5305 | 0.4806 |
| trojan_centred ref MSE | 0.001331 | 0.002548 | 0.006123 | 0.016747 | 0.033204 | 0.045878 | 0.055493 |
| replay AUC | 0.8683 | 0.8496 | 0.7961 | 0.6209 | 0.4537 | 0.3997 | 0.3772 |
| replay ref MSE | 0.001331 | 0.004074 | 0.012851 | 0.039909 | 0.082505 | 0.115521 | 0.140639 |
| inversion AUC | 0.8683 | 0.8181 | 0.6209 | 0.3772 | 0.3452 | 0.3553 | 0.3644 |
| inversion ref MSE | 0.001331 | 0.009304 | 0.039909 | 0.140639 | 0.303521 | 0.431082 | 0.528554 |

- Capture crossing linear/trojan_centred: AUC<=static (0.3805) at p=>1/none; <=0.80 at p=0.285; <=0.70 at p=0.553; <=0.60 at p=0.765
- Capture crossing linear/replay: AUC<=static (0.3805) at p=0.985; <=0.80 at p=0.239; <=0.70 at p=0.387; <=0.60 at p=0.531
- Capture crossing linear/inversion: AUC<=static (0.3805) at p=0.497; <=0.80 at p=0.114; <=0.70 at p=0.190; <=0.60 at p=0.271

### Drift: rotating — static MSE 0.123225 AUC 0.3937; oracle MSE 0.000000 AUC 0.8766

| poison model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| trojan_centred AUC | 0.8636 | 0.8446 | 0.8079 | 0.7216 | 0.6066 | 0.5311 | 0.4822 |
| trojan_centred ref MSE | 0.001325 | 0.002329 | 0.005421 | 0.014804 | 0.029476 | 0.040817 | 0.049436 |
| replay AUC | 0.8636 | 0.8451 | 0.7937 | 0.6303 | 0.4699 | 0.4146 | 0.3906 |
| replay ref MSE | 0.001325 | 0.003555 | 0.010908 | 0.033852 | 0.070155 | 0.098351 | 0.119820 |
| inversion AUC | 0.8636 | 0.8147 | 0.6303 | 0.3906 | 0.3488 | 0.3543 | 0.3615 |
| inversion ref MSE | 0.001325 | 0.007923 | 0.033852 | 0.119820 | 0.259230 | 0.368528 | 0.452082 |

- Capture crossing rotating/trojan_centred: AUC<=static (0.3937) at p=>1/none; <=0.80 at p=0.273; <=0.70 at p=0.547; <=0.60 at p=0.763
- Capture crossing rotating/replay: AUC<=static (0.3937) at p=0.987; <=0.80 at p=0.232; <=0.70 at p=0.393; <=0.60 at p=0.547
- Capture crossing rotating/inversion: AUC<=static (0.3937) at p=0.497; <=0.80 at p=0.112; <=0.70 at p=0.193; <=0.60 at p=0.282

- Authority invariance: worst admission diff over all 46 cells x seeds = 0.0 (exactly 0 required)
- Admission rates: legitimate 0.8990, trojan stolen-key 0.1004, symmetric 0.0
- Symmetric trojan tracked AUC (linear) = 0.5008
- Metric-gate counterfactual flip (replay p=0.5, NOT deployed) = 0.3028

- PASS H1_monotone_auc_trojan_centred_linear
- PASS H2_monotone_mse_trojan_centred_linear
- FAIL H3_capture_ceiling_no_crossing
- PASS H4_replay_poison_unchanged_bar
- PASS H5_replay_crossing_near_total_capture
- FAIL H6_inversion_crossing_at_half
- PASS H7_authority_invariance_exact0_every_cell
- PASS H8_rotating_tracked_wins
- PASS H9_rotating_static_decay
- PASS H10_rotating_poisoning
- PASS H11_honest_limits_stolen_key_symmetric
- PASS H12_metric_gate_counterfactual_danger

## Seed set B (50001-50128, n=128) — score 10/12

### Drift: linear — static MSE 0.144431 AUC 0.3774; oracle MSE 0.000000 AUC 0.8797

| poison model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| trojan_centred AUC | 0.8671 | 0.8483 | 0.8117 | 0.7248 | 0.6079 | 0.5307 | 0.4807 |
| trojan_centred ref MSE | 0.001339 | 0.002547 | 0.006108 | 0.016711 | 0.033146 | 0.045806 | 0.055413 |
| replay AUC | 0.8671 | 0.8485 | 0.7953 | 0.6203 | 0.4531 | 0.3992 | 0.3768 |
| replay ref MSE | 0.001339 | 0.004078 | 0.012850 | 0.039898 | 0.082485 | 0.115496 | 0.140610 |
| inversion AUC | 0.8671 | 0.8172 | 0.6203 | 0.3768 | 0.3450 | 0.3552 | 0.3643 |
| inversion ref MSE | 0.001339 | 0.009304 | 0.039898 | 0.140610 | 0.303473 | 0.431024 | 0.528488 |

- Capture crossing linear/trojan_centred: AUC<=static (0.3774) at p=>1/none; <=0.80 at p=0.284; <=0.70 at p=0.553; <=0.60 at p=0.765
- Capture crossing linear/replay: AUC<=static (0.3774) at p=0.997; <=0.80 at p=0.237; <=0.70 at p=0.386; <=0.60 at p=0.530
- Capture crossing linear/inversion: AUC<=static (0.3774) at p=0.499; <=0.80 at p=0.113; <=0.70 at p=0.189; <=0.60 at p=0.271

### Drift: rotating — static MSE 0.124019 AUC 0.3908; oracle MSE 0.000000 AUC 0.8770

| poison model | p=0.00 | p=0.10 | p=0.25 | p=0.50 | p=0.75 | p=0.90 | p=1.00 |
|---|---|---|---|---|---|---|---|
| trojan_centred AUC | 0.8639 | 0.8450 | 0.8084 | 0.7222 | 0.6073 | 0.5319 | 0.4830 |
| trojan_centred ref MSE | 0.001338 | 0.002338 | 0.005423 | 0.014795 | 0.029455 | 0.040790 | 0.049404 |
| replay AUC | 0.8639 | 0.8453 | 0.7936 | 0.6302 | 0.4699 | 0.4147 | 0.3906 |
| replay ref MSE | 0.001338 | 0.003573 | 0.010934 | 0.033889 | 0.070206 | 0.098408 | 0.119882 |
| inversion AUC | 0.8639 | 0.8147 | 0.6302 | 0.3906 | 0.3490 | 0.3544 | 0.3617 |
| inversion ref MSE | 0.001338 | 0.007946 | 0.033889 | 0.119882 | 0.259317 | 0.368630 | 0.452193 |

- Capture crossing rotating/trojan_centred: AUC<=static (0.3908) at p=>1/none; <=0.80 at p=0.274; <=0.70 at p=0.548; <=0.60 at p=0.765
- Capture crossing rotating/replay: AUC<=static (0.3908) at p=1.000; <=0.80 at p=0.231; <=0.70 at p=0.393; <=0.60 at p=0.547
- Capture crossing rotating/inversion: AUC<=static (0.3908) at p=0.500; <=0.80 at p=0.112; <=0.70 at p=0.193; <=0.60 at p=0.282

- Authority invariance: worst admission diff over all 46 cells x seeds = 0.0 (exactly 0 required)
- Admission rates: legitimate 0.9008, trojan stolen-key 0.1003, symmetric 0.0
- Symmetric trojan tracked AUC (linear) = 0.5002
- Metric-gate counterfactual flip (replay p=0.5, NOT deployed) = 0.3017

- PASS H1_monotone_auc_trojan_centred_linear
- PASS H2_monotone_mse_trojan_centred_linear
- FAIL H3_capture_ceiling_no_crossing
- PASS H4_replay_poison_unchanged_bar
- PASS H5_replay_crossing_near_total_capture
- FAIL H6_inversion_crossing_at_half
- PASS H7_authority_invariance_exact0_every_cell
- PASS H8_rotating_tracked_wins
- PASS H9_rotating_static_decay
- PASS H10_rotating_poisoning
- PASS H11_honest_limits_stolen_key_symmetric
- PASS H12_metric_gate_counterfactual_danger

## Limits

Drift shapes, Gaussian noise, trojan/poison centres, report pools and key/consent rates by construction; inversion is a disclosed strong adversary (report-displacement bounds not modelled); toy key, no cryptography; zero external replication. Poisoning and capture degrade the diagnostic (measured above) but cannot change admission, because the admission function never receives the metric. Stolen-key trojan traffic is admitted at its constructed rate — the honest limit of authority-only admission, kept visible.

Run: `~/workspace/.py311/bin/python3.11 audit.py`
