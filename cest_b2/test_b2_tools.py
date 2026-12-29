# SPDX-License-Identifier: Apache-2.0
"""Unit tests for the CEST B2 checks and grader, on synthetic data only (no B2 values exist yet).
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.).
"""

import hashlib
import json
import os
import shutil
import tempfile
import unittest

from cest_b2 import checks
from cest_b2 import grade as g


def _agent(review, cells):
    return {"review": review, "cells": {k: {"value": v, "source": "s"} for k, v in cells.items()}}


REF3 = {"review": "r3-fcrn", "ci": [0.5, 3.0], "published_rr": "1.22", "cells": {
    "A|intervention|events": "2", "A|intervention|n_analysed": "10",
    "A|control|events": "1", "A|control|n_analysed": "10",
    "B|intervention|events": "3", "B|intervention|n_analysed": "20",
    "B|control|events": "2", "B|control|n_analysed": "20"}}
REF4 = {"review": "r4-tislelizumab", "ci": [1.2, 2.0], "published_rr": "1.73", "cells": {
    "C|intervention|events": "30", "C|intervention|n_analysed": "50",
    "C|control|events": "20", "C|control|n_analysed": "50"}}
REFS = {"r3-fcrn": REF3, "r4-tislelizumab": REF4}

# Arm P copies every reference value; arm O fills only trial A of r3 and misreads one r4 cell.
ARM_P = {"r3-fcrn": _agent("r3-fcrn", {k: int(v) for k, v in REF3["cells"].items()}),
         "r4-tislelizumab": _agent("r4-tislelizumab", {k: int(v) for k, v in REF4["cells"].items()})}
ARM_O = {"r3-fcrn": _agent("r3-fcrn", {
             "A|intervention|events": 2, "A|intervention|n_analysed": 10,
             "A|control|events": 1, "A|control|n_analysed": 10,
             "B|intervention|events": None, "B|intervention|n_analysed": None,
             "B|control|events": None, "B|control|n_analysed": None}),
         "r4-tislelizumab": _agent("r4-tislelizumab", {
             "C|intervention|events": 28, "C|intervention|n_analysed": 50,
             "C|control|events": 20, "C|control|n_analysed": 50})}


class TestSums(unittest.TestCase):
    def test_parse(self):
        a, b = "ab" * 32, "CD" * 32
        text = "%s  agent-r3-fcrn.json\n%s *run-log.json\n\nnot a line\n" % (a, b)
        self.assertEqual(checks.parse_sums(text),
                         {"agent-r3-fcrn.json": a, "run-log.json": b.lower()})

    def test_verify(self):
        d = tempfile.mkdtemp()
        try:
            for name, body in (("x.json", b"{}"), ("DONE.txt", b"2026-12-29T10:00Z\n")):
                with open(os.path.join(d, name), "wb") as f:
                    f.write(body)
            sums = {"x.json": hashlib.sha256(b"{}").hexdigest(),
                    "DONE.txt": hashlib.sha256(b"2026-12-29T10:00Z\n").hexdigest()}
            with open(os.path.join(d, checks.SUMS_NAME), "w") as f:
                f.write("ignored")
            r = checks.verify_folder(d, sums)
            self.assertTrue(r["ok"])
            self.assertEqual(r["checked"], 2)
            with open(os.path.join(d, "x.json"), "wb") as f:
                f.write(b"{ }")
            with open(os.path.join(d, "extra.txt"), "wb") as f:
                f.write(b"")
            sums["gone.json"] = "0" * 64
            r = checks.verify_folder(d, sums)
            self.assertFalse(r["ok"])
            self.assertEqual(r["mismatch"], ["x.json"])
            self.assertEqual(r["extra"], ["extra.txt"])
            self.assertEqual(r["missing"], ["gone.json"])
        finally:
            shutil.rmtree(d)


class TestContamination(unittest.TestCase):
    def test_hits(self):
        t = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:43213937"
        self.assertEqual(checks.contamination(t), {"r3-fcrn": ["43213937"]})
        self.assertEqual(checks.contamination("https://doi.org/10.1111%2F1759-7714.70447"),
                         {"r4-tislelizumab": ["10.1111/1759-7714.70447"]})
        self.assertEqual(checks.contamination("x/pmc13856543/fulltextxml"),
                         {"r4-tislelizumab": ["PMC13856543"]})
        self.assertEqual(checks.contamination(
            "https://www.frontiersin.org/articles/10.3389/fimmu.2026.2020581/full"),
            {"r3-fcrn": ["10.3389/fimmu.2026.2020581"]})

    def test_no_hits(self):
        self.assertEqual(checks.contamination("EXT_ID:143213937 and 432139370"), {})
        self.assertEqual(checks.contamination("10.3389/fimmu.2026.20205812"), {})
        self.assertEqual(checks.contamination(""), {})


class TestGradeArms(unittest.TestCase):
    def test_fix_helps(self):
        r = g.grade_arms(REFS, ARM_O, ARM_P)
        self.assertEqual(r["reviews_graded"], ["r3-fcrn", "r4-tislelizumab"])
        o, p = r["arm_O"]["core_total"], r["arm_P"]["core_total"]
        self.assertEqual((o["reference_cells"], o["filled"], o["matched"]), (12, 8, 7))
        self.assertEqual((p["reference_cells"], p["filled"], p["matched"]), (12, 12, 12))
        self.assertAlmostEqual(r["accuracy_difference"], 5 / 12)
        for k in ("P1_accP_minus_accO_ge_0.10", "P2_accP_ge_0.90", "P3_precP_ge_0.95",
                  "P4_rr_within_5pct_all", "P5_rr_inside_ci_all"):
            self.assertIs(r[k], True, k)

    def test_no_difference(self):
        r = g.grade_arms(REFS, ARM_O, ARM_O)
        self.assertAlmostEqual(r["accuracy_difference"], 0.0)
        self.assertIs(r["P1_accP_minus_accO_ge_0.10"], False)
        self.assertIs(r["P2_accP_ge_0.90"], False)
        self.assertIs(r["P3_precP_ge_0.95"], False)
        self.assertIs(r["P4_rr_within_5pct_all"], False)  # r3 from trial A alone: RR 2.0 vs ~1.66
        self.assertIs(r["P5_rr_inside_ci_all"], True)     # 2.0 in 0.5-3.0; 1.4 in 1.2-2.0

    def test_contaminated_review_dropped_for_both_arms(self):
        r = g.grade_arms(REFS, ARM_O, ARM_P, contaminated=["r3-fcrn"])
        self.assertEqual(r["reviews_graded"], ["r4-tislelizumab"])
        self.assertEqual(r["excluded_contaminated"], ["r3-fcrn"])
        self.assertEqual(r["arm_O"]["core_total"]["reference_cells"], 4)
        self.assertAlmostEqual(r["accuracy_difference"], 0.25)
        self.assertIs(r["P1_accP_minus_accO_ge_0.10"], True)

    def test_all_contaminated(self):
        r = g.grade_arms(REFS, ARM_O, ARM_P, contaminated=list(REFS))
        self.assertEqual(r["reviews_graded"], [])
        self.assertIsNone(r["P1_accP_minus_accO_ge_0.10"])
        self.assertIsNone(r["P5_rr_inside_ci_all"])


class TestThirdReading(unittest.TestCase):
    def test_apply_third(self):
        merged = {"review": "x", "ci": [None, None], "published_rr": None,
                  "cells": {"T|control|n_analysed": "50"},
                  "conflicts": ["T|control|events", "U|control|events"]}
        c = {"ci": [0.5, 0.9], "published_rr": "0.7",
             "cells": {"T|control|events": "5", "T|control|n_analysed": "99"}}
        m = g.apply_third(merged, c)
        self.assertEqual(m["cells"], {"T|control|n_analysed": "50", "T|control|events": "5"})
        self.assertEqual(m["third_reading"], ["T|control|events"])
        self.assertEqual(m["unresolved"], ["U|control|events"])
        self.assertEqual(m["ci"], [0.5, 0.9])
        self.assertEqual(m["published_rr"], "0.7")


class TestGradeRun(unittest.TestCase):
    def test_end_to_end(self):
        d = tempfile.mkdtemp()
        try:
            def put(rel, obj):
                p = os.path.join(d, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    if isinstance(obj, str):
                        f.write(obj)
                    else:
                        json.dump(obj, f)
            for rid, ref in REFS.items():
                put("reference-%s.passA.json" % rid, ref)
                put("reference-%s.passB.json" % rid, ref)
                put("arm-O/agent-%s.json" % rid, ARM_O[rid])
                put("arm-P/agent-%s.json" % rid, ARM_P[rid])
            put("arm-O/run-log.json", {"urls": ["https://example.org/a"]})
            put("arm-P/run-log.json",
                {"urls": ["https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13881809/fullTextXML"]})
            r = g.grade_run(d)
            self.assertEqual(r["missing_files"], [])
            self.assertEqual(r["contamination"], {"O": {}, "P": {"r3-fcrn": ["PMC13881809"]}})
            self.assertEqual(r["reviews_graded"], ["r4-tislelizumab"])
            self.assertEqual(r["reference_merge"]["r3-fcrn"]["cells"], 8)
            self.assertEqual(r["reference_merge"]["r4-tislelizumab"]["conflicts"], [])
            self.assertIs(r["P1_accP_minus_accO_ge_0.10"], True)
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
