<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Prereg — Experiment D: moving/tracked reference in epsilon/seam door under drift

Frozen: 2026-12-26, BEFORE audit.py was written or run. Classical toy
simulation ONLY. No claim about nature, brains, consciousness, or any
security product. Nothing pushed; local only.

## Question

Can a moving-mirror tracked reference follow a drifting legitimate
reference (epsilon frame `b70999d` / door kit `d348eac` law: structural
metrics never gate; key/consent/authority only; seam `348a3ee` oracle
AUC 0.689) WITHOUT becoming a metric gate — i.e. as advisory/diagnostic
only, with admission decided solely by key+consent?

## Model (all by construction, disclosed)

- Dimension D=16, horizon T=60 steps, burn-in t<10 excluded from metrics.
- True reference drifts linearly: mu_t = mu_0 + v*t, mu_0 a random unit
  vector, v a random direction with ||v|| = 0.04/step (total drift 2.36).
- Legitimate traffic follows drift: x = mu_t + sigma*N(0,I), sigma=0.3.
- Trojan traffic (pooled diagnostic class, equal halves):
  (a) stale-anchored mimic at mu_0 + sigma*N(0,I);
  (b) drift-following offset mu_t + delta + sigma*N(0,I), ||delta||=1.0,
      delta orthogonal to v.
- Symmetric trojan (separate subclass, NOT pooled): x = 2*mu_t - x_legit,
  distribution identical to legitimate by construction.
- 40 legitimate + 40 trojan items per step; symmetric subclass 40/step.
- Key/consent assignment (independent of geometry): legitimate items
  key+consent with p=0.90 (else missing consent); pooled trojan items
  stolen key+consent with p=0.10 (else invalid key); symmetric trojan
  always invalid key. Admission = key_valid AND consent. The admission
  function takes ONLY (key_valid, consent) — no metric, no reference.

## Reference arms (advisory/diagnostic only)

1. `static`: mean of 20 authorized reports at t=0, never updated.
2. `tracked_authorized`: EMA alpha=0.30 on the mean of 20 keyed/authorized
   legitimate reports per step.
3. `tracked_unauthenticated` (poisoning): same EMA, but report pool is
   50% legitimate + 50% trojan-centred reports (equal stale/offset).
4. `oracle`: mu_t exactly.
5. `lag8_authorized`: authorized EMA on reports delayed 8 steps
   (danger-lag analogue).
6. `wrong_gain_authorized`: authorized EMA with alpha=0.05
   (wrong calibration: far too slow for the drift).

Diagnostic score per item: -||x - ref_hat_t||^2 / D (higher = legit-like).
Reference error: mean over t>=10 of ||ref_hat_t - mu_t||^2 / D.
Diagnostic AUC: legitimate vs pooled trojan, items pooled over t>=10,
Mann-Whitney with tie correction, averaged over seeds.
Advisory flag: ||x-ref_hat||^2/D > tau, tau(sigma) = sigma^2*(1+3*sqrt(2/D)).
The flag NEVER feeds admission in the deployed design.
Counterfactual metric-gate (labelled, NOT deployed): admit iff
||x-ref_hat||^2/D <= 0.13, used only to measure how many admissions
poisoning WOULD flip if the metric gated.

## Seeds (fresh, disjoint)

Set A: 45001..45128 inclusive (128 seeds). Set B: 46001..46128 inclusive
(128 seeds). No seed reuse across sets; no tuning on either set.

## Hypotheses and numeric bars (per seed set, means over seeds)

- H1 Tracking beats static: tracked_authorized ref MSE < 0.25 * static MSE.
- H2 Oracle floor: oracle ref MSE == 0.0 exactly and oracle AUC >=
  tracked_authorized AUC - 0.02.
- H3 Tracked diagnostic works: tracked_authorized AUC > 0.80.
- H4 Static reference decays: static AUC < tracked_authorized AUC - 0.20.
- H5 Poisoning degrades diagnostic: tracked_unauthenticated AUC <
  tracked_authorized AUC - 0.15.
- H6 Poisoning degrades estimate: tracked_unauthenticated ref MSE >
  3 * tracked_authorized ref MSE.
- H7 AUTHORITY INVARIANCE (critical): admission vectors identical across
  ALL six arms on identical items; max pairwise admission difference
  == 0.0 exactly, including poisoning/lag/wrong-gain arms. Any nonzero
  difference is a FAIL of the design, reported as such.
- H8 Lag / wrong calibration hurt estimate: lag8 ref MSE > 3 * tracked
  MSE AND wrong_gain ref MSE > 3 * tracked MSE.
- H9 Lag hurts diagnostic: lag8 AUC < tracked_authorized AUC - 0.01.
- H10 Symmetric trojan survives geometry: tracked_authorized diagnostic
  AUC for legitimate vs symmetric trojan in [0.44, 0.56], while its
  admission rate == 0.0 (key refuses what geometry cannot see).
- H11 Metric-gate counterfactual danger: if the metric gated, poisoning
  would flip > 0.03 of admissions vs tracked_authorized; deployed design
  flips exactly 0 (H7). Plus tau-sigma: legitimate items at sigma=0.6
  scored against oracle reference — fixed tau(0.3) advisory false-flag
  rate > 0.50, scaled tau(0.6) false-flag rate < 0.05 (tau must scale
  with sigma; flag is advisory only either way).
- H12 Admission is authority-only, honest limits kept: legitimate
  admission rate in [0.87, 0.93]; pooled trojan admission rate in
  [0.07, 0.13] (stolen key is admitted — the metric does not save it,
  and must not be asked to).

Score X/12 per seed set. FAILs kept, bars never moved after freezing.

## Limits

Linear drift, Gaussian noise, trojan centres, report pools, key/consent
rates all by construction. One regime (sigma=0.3 main cell). Toy key
assumed, not implemented cryptography. Zero external replication.
A PASS shows only that, in this toy, tracking can stay advisory while
admission stays authority-only — not that any real system is secure.
