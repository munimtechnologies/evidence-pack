# SPDX-License-Identifier: Apache-2.0
"""Hand-checked tests for cest_b1.compare. Made with AI agents (Claude) in MV2's name."""

import math
import unittest

from cest_b1 import compare as c


def ent(v, s="p. 3, Table 1"):
    return {"value": v, "source": s}


class TestMatch(unittest.TestCase):
    def test_decimals(self):
        self.assertEqual(c.decimals("120"), 0)
        self.assertEqual(c.decimals("63.2"), 1)
        self.assertEqual(c.decimals("12.50"), 2)

    def test_num_match(self):
        self.assertTrue(c.num_match("63.2", 63.24))
        self.assertFalse(c.num_match("63.2", 63.26))
        self.assertTrue(c.num_match("120", 120))
        self.assertFalse(c.num_match("120", 121))
        self.assertFalse(c.num_match("120", "n/a"))
        self.assertFalse(c.num_match("120", None))

    def test_text_match(self):
        self.assertTrue(c.text_match("Japan", " japan "))
        self.assertFalse(c.text_match("Japan", "China"))
        self.assertFalse(c.text_match("Japan", None))

    def test_filled_needs_source(self):
        self.assertTrue(c.is_filled(ent(5)))
        self.assertFalse(c.is_filled({"value": 5, "source": " "}))
        self.assertFalse(c.is_filled({"value": None, "source": "x"}))
        self.assertFalse(c.is_filled(None))


class TestGradeCells(unittest.TestCase):
    def test_counts(self):
        ref = {"A|intervention|events": "10", "A|control|events": "20",
               "A|intervention|n_analysed": "100", "A|trial|country": "Japan",
               "A|intervention|age": "63.2"}
        ag = {"A|intervention|events": ent(10), "A|control|events": ent(21),
              "A|trial|country": ent("japan"), "A|intervention|age": ent(63.2, "")}
        g = c.grade_cells(ref, ag)
        self.assertEqual(g["core"]["reference_cells"], 3)
        self.assertEqual(g["core"]["filled"], 2)
        self.assertEqual(g["core"]["matched"], 1)
        self.assertAlmostEqual(g["core"]["accuracy"], 1 / 3, places=12)
        self.assertAlmostEqual(g["core"]["precision"], 0.5, places=12)
        self.assertEqual(g["core"]["mismatches"], ["A|control|events"])
        self.assertEqual(g["core"]["abstained"], ["A|intervention|n_analysed"])
        self.assertEqual(g["secondary"]["reference_cells"], 2)
        self.assertEqual(g["secondary"]["filled"], 1)
        self.assertEqual(g["secondary"]["matched"], 1)


class TestPooling(unittest.TestCase):
    def test_identical_trials(self):
        rr, tau2, k = c.dl_pooled_rr([(10, 100, 20, 100), (10, 100, 20, 100)])
        self.assertAlmostEqual(rr, 0.5, places=12)
        self.assertEqual(tau2, 0.0)
        self.assertEqual(k, 2)

    def test_zero_cell_single_trial(self):
        rr, tau2, k = c.dl_pooled_rr([(0, 10, 5, 10)])
        self.assertAlmostEqual(rr, 1 / 11, places=12)
        self.assertEqual(k, 1)

    def test_double_zero_dropped(self):
        rr, tau2, k = c.dl_pooled_rr([(0, 10, 0, 10), (10, 100, 20, 100)])
        self.assertAlmostEqual(rr, 0.5, places=12)
        self.assertEqual(k, 1)

    def test_heterogeneous(self):
        rr, tau2, k = c.dl_pooled_rr([(10, 100, 20, 100), (30, 100, 20, 100)])
        self.assertTrue(tau2 > 0.4 and tau2 < 0.6)
        self.assertTrue(0.5 < rr < 1.5)
        self.assertEqual(k, 2)

    def test_empty(self):
        self.assertEqual(c.dl_pooled_rr([]), (None, None, 0))


class TestGradeAll(unittest.TestCase):
    def make(self):
        ref = {"review": "r", "ci": [0.4, 0.6], "cells": {}}
        ag = {"review": "r", "cells": {}}
        for t in ("A", "B"):
            for arm, e in (("intervention", "10"), ("control", "20")):
                ref["cells"]["%s|%s|events" % (t, arm)] = e
                ref["cells"]["%s|%s|n_analysed" % (t, arm)] = "100"
                ag["cells"]["%s|%s|events" % (t, arm)] = ent(int(e))
                ag["cells"]["%s|%s|n_analysed" % (t, arm)] = ent(100)
        return ref, ag

    def test_perfect_agent(self):
        ref, ag = self.make()
        res = c.grade_all([(ref, ag)])
        self.assertEqual(res["core_total"]["reference_cells"], 8)
        self.assertEqual(res["core_total"]["matched"], 8)
        self.assertTrue(res["H1_core_accuracy_ge_0.90"])
        self.assertTrue(res["H2_core_precision_ge_0.95"])
        self.assertTrue(res["H3_all_reviews"])
        self.assertTrue(res["H4_all_reviews"])
        self.assertAlmostEqual(res["reviews"][0]["pooled"]["rr_agent_tables"], 0.5, places=12)

    def test_agent_missing_trial(self):
        ref, ag = self.make()
        del ag["cells"]["B|control|events"]
        res = c.grade_all([(ref, ag)])
        self.assertEqual(res["core_total"]["matched"], 7)
        self.assertFalse(res["H1_core_accuracy_ge_0.90"])
        self.assertTrue(res["H2_core_precision_ge_0.95"])
        p = res["reviews"][0]["pooled"]
        self.assertEqual(p["trials_missing_from_agent_pool"], ["B"])
        self.assertEqual(p["k_agent"], 1)
        self.assertTrue(p["H3_within_5pct"])

    def test_deterministic(self):
        ref, ag = self.make()
        self.assertEqual(c.grade_all([(ref, ag)]), c.grade_all([(ref, ag)]))


if __name__ == "__main__":
    unittest.main()
