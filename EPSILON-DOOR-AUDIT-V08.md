<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Epsilon v0.8.0 — Door Audit, Fixed (2026-12-25)

A friendly door checks the key first, looks in the mirror second, and never
lets the mirror decide who is allowed in.

Classical toy only. No quantum, chemistry, coherence, brain, or nature claim.
Local only, nothing pushed. Zero external replication.

## Ron Chiarello context, honest boundary
His post: pentacene molecules on hexagonal boron nitride, deuteration
extending spin coherence more than tenfold, 214 microseconds at 4 K, possible
room-temperature magnetic sensing. That is real molecular engineering.
This harness does not model molecules or coherence. The only shared lesson is
audit logic: geometry and environment change what a measurement means, so
check the symmetry class and the authority before trusting the reading.

## Critique of the supplied sketch — real defects, all fixed
1. Observer diff was max|initial-initial| plus a hardcoded 0.0. Now paired
   same-seed trajectories with/without observer, plus leaky control.
2. Asymmetric raw MSE was mean((payload-payload)^2) = 0. Now noisy
   asymmetric observation vs asymmetric truth.
3. Negating the first half is not the odd component under reversal. Now
   odd = (x - flip(x))/2; mirror(odd)=0 reported as identity, unscored.
4. Stale template offset/threshold arbitrary, one sample. Now calibrated
   RMS threshold tau=0.45, n=64/arm, rates.
5. Authority only sign/verify. Now forged, tampered, replayed nonce, and
   wrong-context tags all tested.
6. Drift confounded observer with random walk. Arms separated.
7. One seed, no controls. Now A/B seed sets, sham mirror, sigma sweep.

## Measured (preregistered sigma=0.3, n=64/arm, 8/8 both seed sets)
- Authority: valid 1.0; forged/tampered/replay/wrong-context 0.0 each.
- Observer: paired read-only diff exactly 0.0; leaky mean 0.437 (A).
- Symmetric mirror: raw 0.0894, mirror 0.0383,
  ratio 0.429 A / 0.512 B (1D orbit theory 0.5, not 2D D2 0.25);
  sham 0.2639.
- Asymmetric: raw 0.0933, mirror 0.5529 — mirror harms.
- Accumulation: trusted gain 0.100 step 1 -> 2.000 step 20; untrusted 0.0.
  Per-step budget does not contain cumulative drift.
- Template: stale honest-pass 0.0; trusted refresh honest-pass 1.0;
  poisoned refresh trojan-pass 1.0, honest-pass 0.0;
  authority-gated refresh trojan-pass 0.0, honest-pass 0.0 (named cost:
  honest shifted input waits for a signed refresh).
- Kills K18-K20 not triggered. Full suite tests 53/53.

## Sweep scope kept (bars frozen at sigma=0.3)
Sigma 0.6: 6/8 both sets. Sigma 1.0: 4/8 both sets. Fixed tau quarantines
nearly everyone once sigma>=0.6 — tau must scale with estimated sigma
(v0.7 selector). Asymmetric mirror harm crosses over near sigma=1.0.
Sham stops separating at sigma=1.0. Mirror ratio sigma-invariant per seed
set because standardized draws are scaled — disclosed.

## Law, sharpened
Authority decides entry. Geometry routes and denoises inside a verified
symmetry class. Refresh is an authority act, not a diagnostic convenience:
unsigned refresh is a poison door; signed refresh is the price of adaptation.

Next falsifiable: tau = k * sigma_est template; signed-refresh latency cost
under honest drift; poison fraction sweep in refresh batch; outside
withheld-seed replication before any stronger claim.

## LinkedIn draft (Jean approves exact text, posts himself)
We fixed our own door test. Two checks were measuring themselves.
Classical toy only: key decides entry, mirror only routes, unsigned
template refresh lets a trojan in, signed refresh keeps it out — and
honest shifted friends wait. Check first. Keep the break.
From Fredericton, disability-led. No one left behind.
https://github.com/sparkainlp-x/epsilon-membrane-frame
sparkainlpx.xyz
https://zenodo.org/records/25546972
