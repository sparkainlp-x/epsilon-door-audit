# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment D2 audit. Classical toy only."""
import inspect

import numpy as np

import audit


def test_admit_key_consent_only():
    assert list(inspect.signature(audit.admit).parameters) == [
        "key_valid", "consent"]
    out = audit.admit([True, True, False, False], [True, False, True, False])
    assert out.tolist() == [True, False, False, False]


def test_auc_known_values():
    assert audit.auc([2, 3], [0, 1]) == 1.0
    assert audit.auc([0, 1], [2, 3]) == 0.0
    assert audit.auc([1, 1], [1, 1]) == 0.5


def test_crossing_fraction():
    p = [0.0, 0.5, 1.0]
    assert audit.crossing_fraction(p, [0.9, 0.7, 0.5], 0.6) == 0.75
    assert audit.crossing_fraction(p, [0.9, 0.8, 0.7], 0.6) is None
    assert audit.crossing_fraction(p, [0.5, 0.4, 0.3], 0.6) == 0.0


def test_poison_centres():
    mu = np.tile(np.array([2.0] + [0.0] * 15), (3, 1))
    mu0 = np.array([1.0] + [0.0] * 15)
    delta = np.array([0.0, 1.0] + [0.0] * 14)
    for m in audit.MODELS:  # p=0 is authorized tracking in every model
        assert np.allclose(audit.poison_centre(m, 0.0, mu, mu0, delta), mu)
    # replay total capture = stale anchor; inversion half capture = anchor
    assert np.allclose(audit.poison_centre("replay", 1.0, mu, mu0, delta),
                       mu0)
    assert np.allclose(
        audit.poison_centre("inversion", 0.5, mu, mu0, delta), mu0)
    # trojan_centred p=0.5 reproduces exp-d centre 0.75mu+0.25mu0+0.25delta
    assert np.allclose(
        audit.poison_centre("trojan_centred", 0.5, mu, mu0, delta),
        0.75 * mu + 0.25 * mu0 + 0.25 * delta)


def test_seeds_fresh_disjoint():
    a, b = audit.SEED_SETS["A"], audit.SEED_SETS["B"]
    assert not set(a) & set(b)
    exp_d = set(range(45001, 45129)) | set(range(46001, 46129))
    assert not (set(a) | set(b)) & exp_d


def test_one_seed_invariance_and_cells():
    r = audit.run_seed(49001)
    assert r["admission_max_diff_worst_cell"] == 0.0
    assert all(v == 0.0 for v in r["admission_diff_by_cell"].values())
    assert len(r["cells"]) == 2 * (2 + 3 * len(audit.P_GRID))
    # p=0 identical across models (common random numbers)
    aucs = [r["cells"][f"linear|{m}|p=0.00"]["auc"] for m in audit.MODELS]
    assert aucs[0] == aucs[1] == aucs[2]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
