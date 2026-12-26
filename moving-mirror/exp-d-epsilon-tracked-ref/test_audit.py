# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment D toy. Classical toy only, no product claim."""
import inspect

import numpy as np

import audit


def test_admit_signature_is_authority_only():
    params = list(inspect.signature(audit.admit).parameters)
    assert params == ["key_valid", "consent"]


def test_admit_truth_table():
    assert audit.admit([True, True, False, False],
                       [True, False, True, False]).tolist() == \
        [True, False, False, False]


def test_auc_known_cases():
    assert audit.auc([3, 4], [1, 2]) == 1.0
    assert audit.auc([1, 2], [3, 4]) == 0.0
    assert audit.auc([1, 1], [1, 1]) == 0.5


def test_seed_sets_disjoint_and_fresh():
    a, b = audit.SEED_SETS["A"], audit.SEED_SETS["B"]
    assert a == list(range(45001, 45129))
    assert b == list(range(46001, 46129))
    assert not set(a) & set(b)


def test_one_seed_authority_invariance_exact():
    row = audit.run_seed(45001)
    assert row["admission_max_diff_across_arms"] == 0.0
    assert row["ref_mse"]["oracle"] == 0.0
    assert row["symmetric_admission_rate"] == 0.0


def test_tau_scales_with_sigma():
    assert audit.tau(0.6) == 4 * audit.tau(0.3)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("all tests passed")
