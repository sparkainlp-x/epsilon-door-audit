<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Prereg — Experiment D3: time-stratified diagnostic + lag-compensated tracker (epsilon-door family)

Frozen: 2026-12-26, BEFORE audit.py was written or run. Classical toy
simulation ONLY. No claim about nature, brains, consciousness, or any
security product. Nothing pushed; local only. Old bars never moved,
FAILs kept (exp-d 11/12, exp-d2 10/12 both sets stand as recorded).
NEW preregistration, FRESH disjoint seeds (51001-51128, 52001-52128;
exp-d 45/46k, exp-d2 49/50k not reused).

## Measured mechanism motivating D3 (from exp-d2, stated before D3 data)

Exp-d2 FAILs, identical both seed sets:
- H3: trojan_centred total capture (p=1) pooled AUC 0.481, below the
  preregistered 0.50 floor, though far above static 0.380 (no static
  crossing at any share — that part held). At p=1 the report centre
  0.5mu_t+0.5mu_0+0.5delta is exactly equidistant in expectation from
  legitimate, stale and offset centres, so a lag-free reference should
  give AUC 0.50. The EMA lags the moving centre (velocity 0.5v) toward
  the stale side, breaking the symmetry toward the stale subclass.
- H6: inversion AUC saturates instead of deepening: pooled AUC 0.377
  at p=0.5 (= static, as predicted), 0.345 at p=0.75 (bar: static
  -0.05 = 0.330, FAIL), then RECOVERS to 0.364 at p=1. Pushing the
  reference far beyond the stale anchor inflates all distances and
  their variance together, so pooled-over-time separability floors.

Two candidate mechanisms, tested here without moving any old bar:
1. Evaluation pooling: a door diagnostic acts at one time step.
   Pooling items across 50 drifting steps compares scores from
   different regimes. D3 adds time-stratified AUC (mean over t>=10 of
   within-step legitimate-vs-trojan AUC) alongside pooled AUC, which
   is still reported. Stratified bars are new claims about the
   per-step diagnostic, not a regrade of exp-d2 H3/H6.
2. Tracker lag: an alpha-beta (predictive) tracker with velocity
   state should remove the EMA lag asymmetry at p=1 and reduce
   tracked MSE, while — honestly — not saving the diagnostic from
   poison capture (it follows poison centres more faithfully too).

## Model (exp-d2 retained, disclosed additions only)

Identical to exp-d2: D=16, T=60, burn-in 10, sigma=0.3, 40+40+40
items/step, drifts linear (||v||=0.04) and rotating (omega=0.03),
poison models trojan_centred / replay / inversion, share grid
p in {0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00}, report-mean noise
sigma/sqrt(20), common random numbers across cells within a seed,
key/consent rates legitimate 0.90 / stolen-key trojan 0.10 /
symmetric always invalid, admission = key AND consent only,
recomputed in every cell, metric-gate counterfactual threshold 0.13
(labelled, NOT deployed).
Additions:
- Tracker arm: `ema` (alpha=0.30, exp-d2) and `predictive`
  alpha-beta: predict s+u; s <- (s+u) + alpha*(c-(s+u));
  u <- u + beta*(c-(s+u)); alpha=0.30, beta=0.08, init s=authorized
  t=0 report mean, u=0. Same report centres c as EMA arm.
- Metrics per cell: ref MSE, pooled AUC (exp-d2 definition),
  stratified AUC (mean within-step AUC, t>=10).

## Seeds (fresh, disjoint)

Set A: 51001..51128 inclusive (128). Set B: 52001..52128 inclusive
(128). No tuning on either set.

## Hypotheses and numeric bars (per seed set, means over seeds)

- K1 Stratified symmetry floor (linear, ema): trojan_centred p=1
  stratified AUC in [0.46, 0.54].
- K2 Lag compensation restores symmetry (linear): predictive
  trojan_centred p=1 pooled AUC in [0.47, 0.53] AND closer to 0.50
  than ema pooled AUC at p=1.
- K3 Inversion stratified depth (linear, ema): inversion p=0.75
  stratified AUC < static stratified AUC - 0.05.
- K4 Inversion pooled saturation replicates (linear, ema): pooled
  AUC(p=1) > pooled AUC(p=0.75) AND pooled AUC(p=0.75) >
  static pooled AUC - 0.06 (floor, not deepening).
- K5 Predictive tracking gain, no harm (p=0, both drifts):
  predictive ref MSE < ema ref MSE AND predictive pooled AUC >=
  ema pooled AUC - 0.01.
- K6 Predictive does not save poison (linear, replay p=0.5):
  predictive tracked AUC - predictive replay AUC > 0.15 (the
  unchanged exp-d degradation bar, now under predictive tracker).
- K7 AUTHORITY INVARIANCE (HARD, every cell): admission identical
  across ALL cells (2 drifts x static/oracle x 2 trackers x 3 models
  x 7 shares); worst-seed worst-cell difference == 0.0 exactly.
- K8 Rotating stratified poison law (ema): trojan_centred stratified
  AUC strictly decreases at every grid step, each drop >= 0.002, AND
  p=1 stratified AUC in [0.46, 0.54].
- K9 Replay stratified crossing (linear, ema): |replay p=1 stratified
  AUC - static stratified AUC| <= 0.03 AND replay p=0.5 stratified
  degradation vs tracked stratified AUC > 0.15.
- K10 Honest limits retained (linear): legitimate admission in
  [0.87, 0.93]; stolen-key trojan admission in [0.07, 0.13];
  symmetric trojan ema tracked pooled AUC in [0.44, 0.56] with
  admission rate == 0.0.
- K11 Metric-gate counterfactual danger (linear, ema, replay p=0.5):
  flip rate vs p=0 > 0.08; deployed flips exactly 0 (K7).
- K12 Stratified monotone degradation (linear, ema, trojan_centred):
  stratified AUC strictly decreases at every grid step, each drop
  >= 0.002.

Score X/12 per seed set. FAILs kept, bars never moved after freezing.

## Limits

All construction limits of exp-d2 carry over (toy key, no
cryptography, inversion = disclosed strong adversary, zero external
replication). Stratified AUC is an evaluation choice for a per-step
diagnostic; pooled AUC remains reported so the two can be compared,
and neither regrades exp-d2. Alpha-beta parameters by construction,
not tuned. A PASS shows only toy-internal mechanism behaviour.
