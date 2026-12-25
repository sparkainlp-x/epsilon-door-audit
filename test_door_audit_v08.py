# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from door_audit_sim import (aggregate, mirror, odd, run_accumulation,
                            run_authority, run_observer, run_template,
                            template_decision)

class TestDoorAuditV08(unittest.TestCase):
    def test_authority_arms(self):
        r = run_authority(25130000)
        self.assertTrue(r["valid"])
        self.assertFalse(any(r[k] for k in ("forged", "tampered", "replay", "wrong_context")))
    def test_observer_paired(self):
        r = run_observer(25130000)
        self.assertEqual(r["readonly_diff"], 0.0)
        self.assertGreater(r["leaky_diff"], 0.05)
    def test_odd_mirror_identity_unscored(self):
        rng = np.random.default_rng(1)
        self.assertEqual(float(np.max(np.abs(mirror(odd(rng.normal(size=16)))))), 0.0)
    def test_diagnostic_never_hard_refuses(self):
        self.assertIn(template_decision(np.ones(16) * 99, np.zeros(16)),
                      ("PASS_DIAGNOSTIC", "QUARANTINE_REVIEW"))
    def test_accumulation_untrusted_zero(self):
        self.assertEqual(run_accumulation(25130000, has_key=False)["gain20"], 0.0)
        self.assertGreater(run_accumulation(25130000)["gain20"], 0.4)
    def test_template_poison_vs_gated(self):
        self.assertTrue(run_template(25130000, refresh="poison")["trojan_pass"])
        self.assertFalse(run_template(25130000, refresh="gated")["trojan_pass"])
    def test_aggregate_seed_sets(self):
        for base in (25130000, 25130100):
            self.assertEqual(aggregate(base)["score"], "8/8")

if __name__ == "__main__":
    unittest.main()
