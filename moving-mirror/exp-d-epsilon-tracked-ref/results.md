<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results — Experiment D: tracked epsilon/seam reference under drift

Classical toy simulation ONLY. No nature/brain/consciousness/security-product claim. Tracked reference advisory/diagnostic only; admission key+consent only. Prereg frozen before code (prereg.md). Local only, nothing pushed. FAILs kept.

## Seed set A (45001-45128, n=128) — score 11/12

| arm | ref MSE | diagnostic AUC |
|---|---|---|
| static | 0.144796 | 0.3777 |
| tracked_authorized | 0.001321 | 0.8663 |
| tracked_unauthenticated | 0.016771 | 0.7230 |
| oracle | 0.000000 | 0.8793 |
| lag8_authorized | 0.011252 | 0.7956 |
| wrong_gain_authorized | 0.023146 | 0.7218 |

- Authority invariance: max admission diff across all six arms = 0.0 (worst seed; exactly 0 required)
- Symmetric trojan diagnostic AUC (tracked) = 0.5002; admission rate = 0.0
- Metric-gate counterfactual flip rate (poison vs tracked, NOT deployed) = 0.1463
- Admission rates: legitimate 0.9008, trojan (stolen key) 0.0996
- Tau-sigma advisory flag at sigma=0.6: fixed tau(0.3) false-flag 0.9418, scaled tau(0.6) 0.0074

- PASS H1_tracked_mse_lt_0.25_static
- PASS H2_oracle_floor
- PASS H3_tracked_auc_gt_0.80
- PASS H4_static_auc_decay
- FAIL H5_poison_auc_degrades
- PASS H6_poison_mse_degrades
- PASS H7_authority_invariance_exact0
- PASS H8_lag_wronggain_mse
- PASS H9_lag_auc_hurts
- PASS H10_symmetric_survives_geometry
- PASS H11_metric_gate_danger_and_tau_sigma
- PASS H12_admission_authority_only_rates

## Seed set B (46001-46128, n=128) — score 11/12

| arm | ref MSE | diagnostic AUC |
|---|---|---|
| static | 0.144610 | 0.3771 |
| tracked_authorized | 0.001325 | 0.8664 |
| tracked_unauthenticated | 0.016671 | 0.7238 |
| oracle | 0.000000 | 0.8796 |
| lag8_authorized | 0.011330 | 0.7952 |
| wrong_gain_authorized | 0.023199 | 0.7212 |

- Authority invariance: max admission diff across all six arms = 0.0 (worst seed; exactly 0 required)
- Symmetric trojan diagnostic AUC (tracked) = 0.4998; admission rate = 0.0
- Metric-gate counterfactual flip rate (poison vs tracked, NOT deployed) = 0.1457
- Admission rates: legitimate 0.9001, trojan (stolen key) 0.0998
- Tau-sigma advisory flag at sigma=0.6: fixed tau(0.3) false-flag 0.9411, scaled tau(0.6) 0.0074

- PASS H1_tracked_mse_lt_0.25_static
- PASS H2_oracle_floor
- PASS H3_tracked_auc_gt_0.80
- PASS H4_static_auc_decay
- FAIL H5_poison_auc_degrades
- PASS H6_poison_mse_degrades
- PASS H7_authority_invariance_exact0
- PASS H8_lag_wronggain_mse
- PASS H9_lag_auc_hurts
- PASS H10_symmetric_survives_geometry
- PASS H11_metric_gate_danger_and_tau_sigma
- PASS H12_admission_authority_only_rates

## Limits

Linear drift, Gaussian noise, trojan centres, report pools and key/consent rates by construction; sigma=0.3 main cell; toy key assumed, no cryptography implemented; zero external replication. A PASS shows only that in this toy tracking can stay advisory while admission stays authority-only. Poisoning and lag degrade the diagnostic (measured above) but cannot change admission, because the admission function never receives the metric. Stolen-key trojan traffic is admitted at its constructed rate — the honest limit of authority-only admission, kept visible.

Run: `~/workspace/.py311/bin/python3.11 audit.py`
