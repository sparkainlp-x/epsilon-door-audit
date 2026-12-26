# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment D3 audit. Classical toy only."""
import inspect

import numpy as np

import audit


def test_admit_key_consent_only():
    assert list(inspect.signature(audit.admit).parameters) == [
        "key_valid", "consent"]
    out = audit.admit([True, True, False, False], [True, False, True, False])
    assert out.tolist() == [True, False, False, False]


def test_auc_and_stratified_known():
    assert audit.auc([2, 3], [0, 1]) == 1.0
    assert audit.auc([1, 1], [1, 1]) == 0.5
    pos = np.array([[[2.0, 3.0]], [[0.0, 1.0]]])   # (C=2,t=1,N=2)
    neg = np.array([[[0.0, 1.0]], [[2.0, 3.0]]])
    assert audit.stratified_auc(pos, neg).tolist() == [1.0, 0.0]


def test_predictive_tracks_ramp_better_than_ema():
    # Noiseless ramp centre: alpha-beta should nearly eliminate lag.
    centres = np.zeros((1, audit.T, audit.D))
    centres[0, :, 0] = 0.04 * np.arange(audit.T)
    init = np.zeros(audit.D)
    ema = audit.track(centres, init, "ema")
    pred = audit.track(centres, init, "predictive")
    err = lambda r: np.mean((r[0, audit.BURN:, 0]
                             - centres[0, audit.BURN:, 0]) ** 2)
    assert err(pred) < 0.25 * err(ema)


def test_poison_centres():
    mu = np.tile(np.array([2.0] + [0.0] * 15), (3, 1))
    mu0 = np.array([1.0] + [0.0] * 15)
    delta = np.array([0.0, 1.0] + [0.0] * 14)
    for m in audit.MODELS:
        assert np.allclose(audit.poison_centre(m, 0.0, mu, mu0, delta), mu)
    assert np.allclose(audit.poison_centre("replay", 1.0, mu, mu0, delta),
                       mu0)
    assert np.allclose(
        audit.poison_centre("inversion", 0.5, mu, mu0, delta), mu0)


def test_seeds_fresh_disjoint():
    a, b = audit.SEED_SETS["A"], audit.SEED_SETS["B"]
    assert not set(a) & set(b)
    prior = set()
    for lo in (45001, 46001, 49001, 50001):
        prior |= set(range(lo, lo + 128))
    assert not (set(a) | set(b)) & prior


def test_one_seed_invariance_and_cells():
    r = audit.run_seed(51001)
    assert r["admission_max_diff_worst_cell"] == 0.0
    assert all(v == 0.0 for v in r["admission_diff_by_cell"].values())
    assert len(r["cells"]) == 2 * (2 + 2 * 3 * len(audit.P_GRID))


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
