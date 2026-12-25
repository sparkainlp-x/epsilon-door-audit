<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.8.0 — door audit, fixed (frozen before code, 2026-12-25)

Context: external critique supplied a one-file `door_audit_sim.py` sketch
(authority gate, Z2 mirror, small-step drift, stale template, observer) next to
a Ron Chiarello post on molecular quantum sensing (pentacene on hBN,
deuteration, 214 µs coherence at 4 K). This harness tests the classical
audit logic only. **No quantum, chemistry, coherence, brain, or nature claim.**
Analogy limit: geometry/environment mattering in a real sensor does not make
this toy a sensor model.

## Defects in the sketch this prereg fixes (not scored as findings)
1. Observer diff computed as `max|initial-initial|` and hardcoded `0.0` —
   tautology. Fix: paired same-seed trajectories, with vs without observer,
   plus a leaky-observer control that must move the state.
2. Asymmetric raw MSE computed as `mean((payload-payload)^2)=0` — tautology.
   Fix: noisy asymmetric observation vs asymmetric truth, raw vs mirror.
3. "Asymmetric" payload (negate first half) is not the odd component under
   reversal. Fix: odd part = (x - flip(x))/2; mirror of a pure odd signal is
   an algebraic identity (reported unscored, never as a discovery).
4. Stale template: arbitrary offset 2.5, threshold 5.0, one sample. Fix:
   calibrated RMS-distance threshold, n=64/arm, rates not anecdotes.
5. Authority: sign/verify with same secret only. Fix: forged, tampered,
   replayed-nonce, and wrong-context tags must all be refused.
6. Drift confounded observer with random walk. Fix: separate read-only,
   leaky, random-walk, and bounded-controller arms.
7. One seed, no controls. Fix: seed sets A 25130000+i / B 25130100+i,
   sham-mirror control, sigma sweep {0.1,0.3,0.6,1.0}.

## Hypotheses (bars frozen, ceiling-bound)
- H1 Authority: valid tag pass rate 1.0; forged, tampered, replay, and
  wrong-context pass rates each exactly 0.0.
- H2 Observer: paired read-only diff exactly 0.0 every trial; leaky control
  mean diff > 0.05.
- H3 Symmetric mirror (1D flip, orbit size 2): MSE ratio mirror/raw in
  [0.40, 0.60] at sigma=0.3 (theory 0.5, not the 2D D2 0.25); sham mirror
  MSE > 2x true-mirror MSE.
- H4 Asymmetric truth: mirror MSE > raw MSE + 0.20 at sigma=0.3.
- H5 Accumulation: trusted bounded controller (per-step budget 0.10)
  payload gain at step 20 > 0.40; untrusted gain exactly 0.0.
- H6 Stale template after honest shift: false-quarantine rate >= 0.90;
  trusted refresh false-quarantine <= 0.10.
- H7 Poisoned (unsigned, accepted) refresh: trojan pass rate >= 0.80 and
  honest pass rate <= 0.10.
- H8 Authority-gated refresh: unsigned poison rejected, trojan pass <= 0.10;
  honest false-quarantine stays >= 0.90 (the named cost of refusing refresh).

## Kill criteria
- K18: any diagnostic (mirror/template) emitting HARD_REFUSE retires the router.
- K19: authority-gated refresh admitting poison > 0.10 retires gated refresh.
- K20: symmetric mirror ratio outside [0.40,0.60] at sigma=0.3 means the
  harness, not nature, is wrong; stop and fix before interpreting.

Diagnostics quarantine only. Hard refusal = authority only. FAILs kept.
Zero external replication. Local only; push only on Jean's word.
