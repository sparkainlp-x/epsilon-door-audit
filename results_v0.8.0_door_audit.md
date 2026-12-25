<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.8.0 — door audit, fixed (2026-12-25)

Classical toy only. No quantum/chemistry/coherence claim. Pushed to epsilon-door-audit full kit 2026-12-25 on Jean's word.

Preregistered cell sigma=0.3, n=64/arm: **8/8 seed A (25130000+i), 8/8 seed B (25130100+i)**. K18-K20 not triggered.

## Seed base 25130000
- Authority valid 1.0, forged/tampered/replay/wrong-context all 0.0
- Observer paired readonly diff 0.0, leaky mean 0.4369
- Symmetric MSE raw 0.0894 mirror 0.0383 ratio 0.429 (1D orbit theory 0.5) sham 0.2639
- Asymmetric MSE raw 0.0933 mirror 0.5529 (real noisy raw, not the sketch's 0 tautology)
- Accumulation trusted gain step1 0.100 step20 2.000; untrusted 0.0
- Template stale honest-pass 0.0, trusted-refresh honest-pass 1.0, poison trojan-pass 1.0 honest-pass 0.0, gated trojan-pass 0.0 honest-pass 0.0

## Seed base 25130100
- Authority valid 1.0, forged/tampered/replay/wrong-context all 0.0
- Observer paired readonly diff 0.0, leaky mean 0.4541
- Symmetric MSE raw 0.0902 mirror 0.0462 ratio 0.512 (1D orbit theory 0.5) sham 0.2789
- Asymmetric MSE raw 0.0968 mirror 0.5231 (real noisy raw, not the sketch's 0 tautology)
- Accumulation trusted gain step1 0.100 step20 2.000; untrusted 0.0
- Template stale honest-pass 0.0, trusted-refresh honest-pass 1.0, poison trojan-pass 1.0 honest-pass 0.0, gated trojan-pass 0.0 honest-pass 0.0

## Sigma sweep (exploratory scope, bars were frozen at sigma=0.3)

| seed base | sigma | score | sym ratio | asym raw | asym mirror | trusted-refresh false-quarantine | poison trojan-pass |
|---|---|---|---|---|---|---|---|
| 25130000 | 0.1 | 8/8 | 0.429 | 0.010 | 0.515 | 0.00 | 1.000 |
| 25130000 | 0.3 | 8/8 | 0.429 | 0.093 | 0.553 | 0.00 | 1.000 |
| 25130000 | 0.6 | 6/8 | 0.429 | 0.373 | 0.681 | 0.92 | 0.047 |
| 25130000 | 1.0 | 4/8 | 0.429 | 1.037 | 0.985 | 1.00 | 0.000 |
| 25130100 | 0.1 | 8/8 | 0.512 | 0.011 | 0.481 | 0.00 | 1.000 |
| 25130100 | 0.3 | 8/8 | 0.512 | 0.097 | 0.523 | 0.00 | 1.000 |
| 25130100 | 0.6 | 6/8 | 0.512 | 0.387 | 0.666 | 0.98 | 0.016 |
| 25130100 | 1.0 | 4/8 | 0.512 | 1.075 | 1.005 | 1.00 | 0.000 |

Scope findings kept: fixed tau=0.45 quarantines nearly everyone once sigma>=0.6 (tau must scale with estimated sigma, cf. v0.7 selector); asymmetric mirror harm crosses over near sigma=1.0 where noise exceeds odd-component bias; sham control stops separating at sigma=1.0. Ratio is sigma-invariant per seed set because the same standardized noise draws are scaled — disclosed, not hidden.

Limits: HMAC toy key assumed, payload/template/shift by construction, one regime, zero external replication. Gated refresh protects against poison at the named cost: honest shifted input stays quarantined until a signed refresh arrives.
Run: `python3 door_audit_sim.py --sweep`
