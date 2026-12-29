# SPDX-License-Identifier: Apache-2.0
"""Grade CEST benchmark B2 (pre-registered, findings/ahrq-b2/prereg.md), committed before any run.

Both arms are graded against the same merged reference with the frozen B1 grader
(cest_b1/compare.py, tag v0.9.84) and the B1 merge rule (cest_b1/merge.py), both unchanged.
  P1  arm P core accuracy - arm O core accuracy >= 0.10 (both reviews pooled)
  P2  arm P core accuracy >= 0.90
  P3  arm P core precision >= 0.95
  P4  arm P DerSimonian-Laird RR within 5% of the reference-table RR, every graded review
  P5  arm P RR inside the review's published 95% CI, every graded review
A review whose identifiers appear in either arm's URL log is left out for both arms.

Run folder layout (findings/ahrq-b2/run-1/):
  arm-O/agent-<review>.json, arm-O/run-log.json, arm-P/... (copied unchanged from Inspiron)
  reference-<review>.passA.json, reference-<review>.passB.json, optional .passC.json
Usage (from the repository root): python -m cest_b2.grade --run-dir findings/ahrq-b2/run-1 --out x.json
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). Standard library only.
"""

import argparse
import json
import os

from cest_b1 import compare, merge
from cest_b2 import checks

REVIEWS = ("r3-fcrn", "r4-tislelizumab")
ARMS = ("O", "P")
EPS = 1e-9


def apply_third(merged, passc):
    """Settle A/B conflicts with a third reading: only conflicting keys are taken from pass C."""
    m = dict(merged)
    cells = dict(m.get("cells", {}))
    pc = passc.get("cells", {})
    conflicts = list(m.get("conflicts", []))
    resolved = [k for k in conflicts if k in pc]
    for k in resolved:
        cells[k] = pc[k]
    m["cells"] = cells
    if m.get("ci") in (None, [None, None]) and passc.get("ci") is not None:
        m["ci"] = list(passc["ci"])
    if m.get("published_rr") is None and passc.get("published_rr") is not None:
        m["published_rr"] = passc["published_rr"]
    m["third_reading"] = resolved
    m["unresolved"] = [k for k in conflicts if k not in pc]
    return m


def grade_arms(refs, arm_o, arm_p, contaminated=()):
    """refs / arm_o / arm_p: {review_id: json}. Returns the P1-P5 verdicts and both gradings."""
    excluded = sorted(set(contaminated) & set(refs))
    keep = [r for r in sorted(refs) if r not in excluded]
    out = {"reviews_graded": keep, "excluded_contaminated": excluded}
    if not keep:
        for k in ("P1_accP_minus_accO_ge_0.10", "P2_accP_ge_0.90", "P3_precP_ge_0.95",
                  "P4_rr_within_5pct_all", "P5_rr_inside_ci_all", "accuracy_difference"):
            out[k] = None
        return out
    go = compare.grade_all([(refs[r], arm_o.get(r, {})) for r in keep])
    gp = compare.grade_all([(refs[r], arm_p.get(r, {})) for r in keep])
    acc_o = go["core_total"]["accuracy"]
    acc_p = gp["core_total"]["accuracy"]
    prec_p = gp["core_total"]["precision"]
    diff = (acc_p - acc_o) if (acc_o is not None and acc_p is not None) else None
    out.update({
        "arm_O": go,
        "arm_P": gp,
        "accuracy_difference": diff,
        "P1_accP_minus_accO_ge_0.10": diff is not None and diff >= 0.10 - EPS,
        "P2_accP_ge_0.90": acc_p is not None and acc_p >= 0.90 - EPS,
        "P3_precP_ge_0.95": prec_p is not None and prec_p >= 0.95 - EPS,
        "P4_rr_within_5pct_all": gp["H3_all_reviews"],
        "P5_rr_inside_ci_all": gp["H4_all_reviews"],
    })
    return out


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def merged_reference(run_dir, review):
    m = merge.merge_passes(_load(os.path.join(run_dir, "reference-%s.passA.json" % review)),
                           _load(os.path.join(run_dir, "reference-%s.passB.json" % review)))
    pc = os.path.join(run_dir, "reference-%s.passC.json" % review)
    if os.path.exists(pc):
        m = apply_third(m, _load(pc))
    return m


def grade_run(run_dir, reviews=REVIEWS):
    refs = {r: merged_reference(run_dir, r) for r in reviews}
    agents, contam, missing = {}, {}, []
    for arm in ARMS:
        d = os.path.join(run_dir, "arm-" + arm)
        agents[arm] = {}
        for r in reviews:
            p = os.path.join(d, "agent-%s.json" % r)
            if os.path.exists(p):
                agents[arm][r] = _load(p)
            else:
                missing.append("arm-%s/agent-%s.json" % (arm, r))
        log = os.path.join(d, "run-log.json")
        if os.path.exists(log):
            with open(log, encoding="utf-8") as f:
                contam[arm] = checks.contamination(f.read())
        else:
            contam[arm] = {}
            missing.append("arm-%s/run-log.json" % arm)
    excluded = sorted({r for arm in ARMS for r in contam[arm]} & set(reviews))
    res = grade_arms(refs, agents["O"], agents["P"], excluded)
    res["contamination"] = contam
    res["missing_files"] = missing
    res["reference_merge"] = {
        r: {"cells": len(refs[r]["cells"]), "conflicts": refs[r]["conflicts"],
            "only_a": refs[r]["only_a"], "only_b": refs[r]["only_b"],
            "ci": refs[r]["ci"], "third_reading": refs[r].get("third_reading", []),
            "unresolved": refs[r].get("unresolved", refs[r]["conflicts"])}
        for r in reviews}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description="Grade CEST B2 (pre-registered).")
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = grade_run(a.run_dir)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print(json.dumps({k: v for k, v in res.items() if k not in ("arm_O", "arm_P")},
                     indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
