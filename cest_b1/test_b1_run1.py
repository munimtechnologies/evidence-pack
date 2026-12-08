# SPDX-License-Identifier: Apache-2.0
"""Re-grades CEST B1 run 1 with the frozen grader and checks findings/ahrq-b1/results.json.

The results file was computed by hand; this test recomputes everything from the committed
reference passes and agent outputs, so the results can only be published if they agree.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.).
"""

import json
import os
import unittest

from cest_b1 import compare as c
from cest_b1 import merge as m

HERE = os.path.dirname(os.path.abspath(__file__))
B1 = os.path.join(HERE, os.pardir, "findings", "ahrq-b1")
RUN = os.path.join(B1, "run-1")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def merged(review):
    return m.merge_passes(load(os.path.join(RUN, "reference-%s.passA.json" % review)),
                          load(os.path.join(RUN, "reference-%s.passB.json" % review)))


def graded():
    return c.grade_all([
        (merged("r1-lva"), load(os.path.join(RUN, "agent-r1-lva.json"))),
        (merged("r2-colchicine"), load(os.path.join(RUN, "agent-r2-colchicine.json"))),
    ])


class TestMergeUnit(unittest.TestCase):
    def test_merge_rules(self):
        a = {"review": "x", "ci": [0.5, 0.9], "published_rr": "0.7",
             "cells": {"T|control|events": "5", "T|control|n_analysed": "50", "T|trial|country": "Japan"}}
        b = {"review": "x", "ci": [0.5, 0.9], "published_rr": "0.7",
             "cells": {"T|control|events": "6", "T|control|n_analysed": " 50", "T|trial|followup_months": "12"}}
        r = m.merge_passes(a, b)
        self.assertEqual(r["conflicts"], ["T|control|events"])
        self.assertNotIn("T|control|events", r["cells"])
        self.assertEqual(r["cells"]["T|control|n_analysed"], "50")
        self.assertEqual(r["only_a"], ["T|trial|country"])
        self.assertEqual(r["only_b"], ["T|trial|followup_months"])
        self.assertEqual(r["ci"], [0.5, 0.9])
        b["ci"] = [0.5, 0.8]
        self.assertEqual(m.merge_passes(a, b)["ci"], [None, None])


class TestRun1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r1 = merged("r1-lva")
        cls.r2 = merged("r2-colchicine")
        cls.res = graded()
        cls.pub = load(os.path.join(B1, "results.json"))

    def test_passes_agree(self):
        self.assertEqual(self.r1["conflicts"], [])
        self.assertEqual(self.r1["only_a"], [])
        self.assertEqual(self.r1["only_b"], ["IDEAL-AF|control|lad_mean", "IDEAL-AF|control|lvef_mean",
                                             "IDEAL-AF|intervention|lad_mean", "IDEAL-AF|intervention|lvef_mean"])
        self.assertEqual(len(self.r1["cells"]), 134)
        self.assertEqual(self.r2["conflicts"], [])
        self.assertEqual(self.r2["only_a"] + self.r2["only_b"], [])
        self.assertEqual(len(self.r2["cells"]), 30)
        self.assertEqual(self.r1["ci"], [0.65, 0.91])
        self.assertEqual(self.r2["ci"], [0.65, 1.12])

    def test_core(self):
        tot = self.res["core_total"]
        self.assertEqual((tot["reference_cells"], tot["filled"], tot["matched"]), (68, 44, 36))
        r1, r2 = (g["cells"]["core"] for g in self.res["reviews"])
        self.assertEqual((r1["reference_cells"], r1["filled"], r1["matched"]), (48, 32, 27))
        self.assertEqual((r2["reference_cells"], r2["filled"], r2["matched"]), (20, 12, 9))
        self.assertEqual(sorted(r1["mismatches"]), [
            "IDEAL-AF|control|events", "IDEAL-AF|intervention|events",
            "STABLE-SR-II|control|n_randomized", "STABLE-SR-II|intervention|n_randomized",
            "SUPPRESS-AF|control|n_randomized"])
        self.assertEqual(sorted(r2["mismatches"]), [
            "CONVINCE|control|events", "CONVINCE|control|n_analysed", "CONVINCE|intervention|events"])

    def test_hypotheses(self):
        self.assertFalse(self.res["H1_core_accuracy_ge_0.90"])
        self.assertFalse(self.res["H2_core_precision_ge_0.95"])
        self.assertFalse(self.res["H3_all_reviews"])
        self.assertFalse(self.res["H4_all_reviews"])
        p1, p2 = (g["pooled"] for g in self.res["reviews"])
        self.assertEqual((p1["H3_within_5pct"], p1["H4_inside_published_ci"]), (False, False))
        self.assertEqual((p2["H3_within_5pct"], p2["H4_inside_published_ci"]), (True, True))
        self.assertEqual((p1["k_reference"], p1["k_agent"], p2["k_reference"], p2["k_agent"]), (8, 3, 5, 3))
        self.assertEqual(p1["trials_missing_from_agent_pool"],
                         ["ERASE-AF", "SCAR-AF", "STABLE-SR", "STABLE-SR-II", "SUPPRESS-AF"])
        self.assertEqual(p2["trials_missing_from_agent_pool"], ["COPS", "LODOCO"])

    def test_secondary(self):
        s1, s2 = (g["cells"]["secondary"] for g in self.res["reviews"])
        self.assertEqual((s1["reference_cells"], s1["filled"], s1["matched"]), (86, 36, 33))
        self.assertEqual((s2["reference_cells"], s2["filled"], s2["matched"]), (10, 10, 7))

    def test_results_file_matches(self):
        pub = self.pub
        tot = self.res["core_total"]
        self.assertAlmostEqual(pub["core"]["total"]["accuracy"], tot["accuracy"], delta=1e-4)
        self.assertAlmostEqual(pub["core"]["total"]["precision"], tot["precision"], delta=1e-4)
        for g in self.res["reviews"]:
            mine = pub["pooled"][g["review"]]
            p = g["pooled"]
            for key in ("rr_reference_tables", "rr_agent_tables", "tau2_reference", "tau2_agent"):
                self.assertAlmostEqual(mine[key], p[key], delta=1e-3, msg="%s %s" % (g["review"], key))
            self.assertEqual(mine["H3_within_5pct"], p["H3_within_5pct"])
            self.assertEqual(mine["H4_inside_published_ci"], p["H4_inside_published_ci"])
            sec = pub["descriptive"]["D1_secondary"][g["review"]]
            gs = g["cells"]["secondary"]
            self.assertEqual((sec["reference_cells"], sec["filled"], sec["matched"]),
                             (gs["reference_cells"], gs["filled"], gs["matched"]))
            self.assertEqual(sorted(sec["mismatches"]), sorted(gs["mismatches"]))
        self.assertEqual(sorted(a["cell"] for a in pub["descriptive"]["D4_adjudication"]),
                         sorted(self.res["reviews"][0]["cells"]["core"]["mismatches"]
                                + self.res["reviews"][1]["cells"]["core"]["mismatches"]))


if __name__ == "__main__":
    unittest.main()
