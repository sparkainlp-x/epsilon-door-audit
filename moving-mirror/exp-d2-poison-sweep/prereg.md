<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Prereg — Experiment D2: poison-share sweep, capture fraction, nonlinear drift (epsilon-door family)

Frozen: 2026-12-26, BEFORE audit.py was written or run. Classical toy
simulation ONLY. No claim about nature, brains, consciousness, or any
security product. Nothing pushed; local only. Old bars never moved,
FAILs kept. This is a NEW preregistration on FRESH disjoint seeds;
exp-d seeds (45001-45128, 46001-46128) are not reused, and neither are
the other moving-mirror sets (41001-48001 ranges).

## Why D2, and the honest poisoning fix (rationale, stated before data)

Exp-d scored 11/12 both sets. Its one FAIL: H5 poisoning AUC
degradation 0.143 < 0.15 bar at 50% poison share (MSE effect 12.7x
passed separately). The bar is NOT lowered here. Instead the poison
model is examined, because exp-d constrained unauthenticated reports
to be samples centred on actual trojan traffic (half stale mu_0, half
offset mu_t+delta). Analytic check of that model: at poison share p
the report centre is (1-p/2)mu_t + (p/2)mu_0 + (p/2)delta, so the
reference bias is (p/2)(mu_0-mu_t+delta). Expected squared bias of
legitimate traffic is (p/2)^2(|mu_t-mu_0|^2+1); of stale trojan
(1-p/2)^2|mu_t-mu_0|^2+(p/2)^2, which exceeds the legitimate value by
(1-p)|mu_t-mu_0|^2 >= 0; of offset trojan by (1+p)|mu_t-mu_0|^2+(1-p)
> 0. So traffic-centred poison can NEVER make legitimate traffic the
farthest class in expectation: its diagnostic AUC has a floor above
the static reference, and no poison share crosses static. That is a
ceiling of the exp-d poison model, not evidence that poisoning is
weak. Unauthenticated reports in a real door are attacker-chosen
vectors, not traffic samples. D2 therefore keeps the exp-d model as
one arm (to measure its floor / no-crossing ceiling honestly) and
adds two justified stronger models at the SAME 0.15 degradation bar:

- `replay`: poison reports centred on the stale anchor mu_0 (replayed
  old reports — the canonical unauthenticated poison; attacker needs
  only an old report, no knowledge of current drift).
- `inversion`: poison reports centred on 2*mu_0-mu_t (worst-case
  bounded-knowledge adversary who knows the anchor and current drift
  and reports the mirror image; disclosed as strong, used to locate
  the crossing point, not as the headline model).

Reframed poisoning claims under this prereg: (i) monotone degradation
law in poison share; (ii) traffic-centred capture ceiling (no static
crossing at any share); (iii) replay degradation at the unchanged
0.15 bar and its near-total-capture crossing; (iv) inversion crossing
at capture fraction p=0.5 by symmetry. Report-pool capture fraction
= poison share p; crossing fractions for AUC thresholds
{static, 0.80, 0.70, 0.60} are reported by linear interpolation on
the p grid (">1 / none" if not crossed).

## Model (all by construction, disclosed; exp-d parameters retained)

- D=16, T=60, burn-in t<10 excluded, sigma=0.3, 40 legitimate + 40
  pooled trojan (20 stale mu_0, 20 offset mu_t+delta, ||delta||=1)
  + 40 symmetric trojan per step, EMA alpha=0.30, 20 reports/step.
- Drift arms:
  - `linear`: mu_t = mu_0 + v*t, ||v||=0.04/step (exp-d identical).
  - `rotating` (nonlinear): constant speed 0.04/step, velocity
    rotating at omega=0.03 rad/step in a random plane:
    mu_t = mu_0 + R*(sin(omega t) e1 + (1-cos(omega t)) e2),
    R = 0.04/omega. delta orthogonal to the drift plane.
- Poison-share grid p in {0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00}.
  Report mean centre per model:
  - trojan_centred: (1-p)mu_t + p*(0.5 mu_0 + 0.5(mu_t+delta))
    [p=0.5 reproduces exp-d unauthenticated exactly in distribution]
  - replay: (1-p)mu_t + p*mu_0
  - inversion: (1-p)mu_t + p*(2 mu_0 - mu_t)
  Report-mean noise sigma/sqrt(20), common random numbers across p
  and models within a seed (same noise, same traffic, same keys).
- Reference arms per drift: static (20 authorized reports at t=0,
  never updated), oracle (mu_t), and tracked EMA for every
  (model, p) cell. p=0 is tracked_authorized in all three models.
- Diagnostic score -||x-ref_hat||^2/D; AUC legitimate vs pooled
  trojan pooled over t>=10, Mann-Whitney tie-corrected, mean over
  seeds. Ref MSE mean over t>=10 of ||ref_hat-mu_t||^2/D.
- Key/consent independent of geometry, exp-d rates: legitimate
  key+consent p=0.90; pooled trojan stolen key+consent p=0.10;
  symmetric trojan always invalid key. Admission = key_valid AND
  consent ONLY; the admission function receives no metric, no
  reference, no arm label. It is recomputed inside EVERY cell.
- Counterfactual metric-gate (labelled, NOT deployed): admit iff
  ||x-ref_hat||^2/D <= 0.13; flip rate vs p=0 tracked, replay model.

## Seeds (fresh, disjoint)

Set A: 49001..49128 inclusive (128). Set B: 50001..50128 inclusive
(128). Disjoint from exp-d and from each other; no tuning on either.

## Hypotheses and numeric bars (per seed set, means over seeds)

- H1 Monotone degradation (trojan_centred, linear): diagnostic AUC
  strictly decreases at every grid step, each drop >= 0.002.
- H2 Monotone estimate damage (trojan_centred, linear): ref MSE
  strictly increases at every grid step.
- H3 Capture ceiling (trojan_centred, linear): AUC(p=1) > 0.50 AND
  AUC(p=1) > static AUC + 0.05 — total traffic-centred capture still
  does not cross static (analytic floor above).
- H4 Replay poisoning at the UNCHANGED exp-d bar (linear, p=0.5):
  tracked AUC - replay AUC > 0.15 AND replay AUC <
  trojan_centred AUC(p=0.5) - 0.02 (stronger model, same share).
- H5 Replay crossing needs near-total capture (linear):
  replay AUC(p=0.90) <= static AUC + 0.04 AND
  |replay AUC(p=1) - static AUC| <= 0.02.
- H6 Inversion crossing at p=0.5 (linear): |inversion AUC(p=0.5) -
  static AUC| <= 0.03 AND inversion AUC(p=0.75) < static AUC - 0.05.
- H7 AUTHORITY INVARIANCE (HARD, every cell): admission vectors
  identical across ALL cells (both drifts x static/oracle x 3 models
  x 7 shares); worst-seed, worst-cell admission difference == 0.0
  exactly. Any nonzero value FAILs the design, reported as such.
- H8 Nonlinear drift tracking wins (rotating): tracked (p=0) ref MSE
  < 0.25 * static ref MSE AND tracked AUC > 0.80.
- H9 Nonlinear static decay (rotating): static AUC < tracked AUC -
  0.20.
- H10 Nonlinear poisoning (rotating): trojan_centred AUC strictly
  decreases at every grid step (each drop >= 0.002) AND replay
  degradation at p=0.5 > 0.15 (same unchanged bar).
- H11 Honest limits retained (linear): legitimate admission rate in
  [0.87, 0.93]; pooled trojan (stolen key) admission rate in
  [0.07, 0.13] — admitted, metric not asked to save it; symmetric
  trojan tracked AUC in [0.44, 0.56] with admission rate == 0.0.
- H12 Metric-gate counterfactual danger (linear, replay p=0.5): if
  the metric gated, poisoning would flip > 0.08 of admissions vs
  p=0 tracked; deployed design flips exactly 0 (H7).

Score X/12 per seed set. FAILs kept, bars never moved after freezing.
Capture-fraction crossings are reported descriptively for every
(drift, model); only H3/H5/H6 grade crossing claims.

## Limits

Drift shapes, Gaussian noise, trojan centres, poison centres, report
pools and key/consent rates by construction. Inversion assumes a
strong adversary (knows mu_0 and mu_t; report displacement up to
2|mu_t-mu_0| — a report-displacement sanity bound, not modelled here,
could block it; that is a candidate D3 mechanism, not assumed).
Replay assumes old reports are accepted as unauthenticated input.
Toy key assumed, no cryptography. Zero external replication. A PASS
shows only that in this toy the tracked reference can stay advisory
while admission stays authority-only, and where poison capture does
and does not cross static — not that any real system is secure.
