# SPDX-License-Identifier: Apache-2.0
"""Deterministic grader for the CEST benchmark B1 (agent data extraction vs a published review).

Pre-registered in findings/ahrq-b1/prereg.md. Made with AI agents (Claude) working in MV2's
name (MV2, Munim, Inc.). Standard library only.

Cells are keyed "trial_id|arm|field" with arm in {"intervention", "control", "trial"}.
Reference file: {"review": str, "ci": [lo, hi], "cells": {key: "string value as printed"}}.
Agent file:     {"review": str, "cells": {key: {"value": number|str|null, "source": str}}}.
A reference value is a string so its printed precision is known.
"""

import argparse
import json
import math

CORE_FIELDS = ("n_randomized", "events", "n_analysed")
TEXT_FIELDS = ("country",)


def decimals(ref):
    s = str(ref).strip()
    if "." in s:
        return len(s.split(".", 1)[1])
    return 0


def num_match(ref, value):
    """True if value equals the printed reference within half a unit of its last digit."""
    try:
        r = float(str(ref).strip())
        a = float(value)
    except (TypeError, ValueError):
        return False
    if math.isnan(a):
        return False
    return abs(a - r) <= 0.5 * 10 ** (-decimals(ref)) + 1e-9


def text_match(ref, value):
    if value is None:
        return False
    return " ".join(str(ref).lower().split()) == " ".join(str(value).lower().split())


def field_of(key):
    return key.split("|")[2]


def is_filled(entry):
    """An agent cell counts only if it has a value and a non-empty source."""
    if not isinstance(entry, dict):
        return False
    if entry.get("value") is None:
        return False
    src = entry.get("source")
    return isinstance(src, str) and src.strip() != ""


def cell_match(key, ref, entry):
    if not is_filled(entry):
        return False
    if field_of(key) in TEXT_FIELDS:
        return text_match(ref, entry["value"])
    return num_match(ref, entry["value"])


def grade_cells(ref_cells, agent_cells):
    out = {}
    for tier in ("core", "secondary"):
        keys = sorted(k for k in ref_cells
                      if (field_of(k) in CORE_FIELDS) == (tier == "core"))
        n_ref = len(keys)
        filled = [k for k in keys if is_filled(agent_cells.get(k))]
        matched = [k for k in filled if cell_match(k, ref_cells[k], agent_cells.get(k))]
        out[tier] = {
            "reference_cells": n_ref,
            "filled": len(filled),
            "matched": len(matched),
            "accuracy": (len(matched) / n_ref) if n_ref else None,
            "precision": (len(matched) / len(filled)) if filled else None,
            "mismatches": [k for k in filled if k not in matched],
            "abstained": [k for k in keys if k not in filled],
        }
    return out


def tables(cells, getter):
    """2x2 tables (e1, n1, e0, n0) per trial from events and n_analysed cells."""
    trials = sorted({k.split("|")[0] for k in cells if field_of(k) == "events"})
    out = {}
    for t in trials:
        vals = []
        for arm in ("intervention", "control"):
            for f in ("events", "n_analysed"):
                v = getter(cells.get("%s|%s|%s" % (t, arm, f)))
                vals.append(v)
        if all(v is not None for v in vals):
            out[t] = tuple(vals)
    return out


def ref_getter(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def agent_getter(entry):
    if not is_filled(entry):
        return None
    try:
        return float(entry["value"])
    except (TypeError, ValueError):
        return None


def dl_pooled_rr(tabs):
    """DerSimonian-Laird random-effects risk ratio. Returns (rr, tau2, k).

    Trials with no events in both arms (or all events in both) are dropped; a trial with a
    zero cell gets 0.5 added to all four cells.
    """
    ys, vs = [], []
    for e1, n1, e0, n0 in tabs:
        if (e1 == 0 and e0 == 0) or (e1 == n1 and e0 == n0):
            continue
        a, b, c, d = e1, n1 - e1, e0, n0 - e0
        if min(a, b, c, d) == 0:
            a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
        ys.append(math.log((a / (a + b)) / (c / (c + d))))
        vs.append(1.0 / a - 1.0 / (a + b) + 1.0 / c - 1.0 / (c + d))
    k = len(ys)
    if k == 0:
        return None, None, 0
    w = [1.0 / v for v in vs]
    sw = sum(w)
    ybar = sum(wi * yi for wi, yi in zip(w, ys)) / sw
    tau2 = 0.0
    if k > 1:
        q = sum(wi * (yi - ybar) ** 2 for wi, yi in zip(w, ys))
        c_ = sw - sum(wi * wi for wi in w) / sw
        tau2 = max(0.0, (q - (k - 1)) / c_)
    ws = [1.0 / (v + tau2) for v in vs]
    mu = sum(wi * yi for wi, yi in zip(ws, ys)) / sum(ws)
    return math.exp(mu), tau2, k


def grade_review(ref, agent):
    cells = grade_cells(ref["cells"], agent.get("cells", {}))
    rt = tables(ref["cells"], ref_getter)
    at = tables(agent.get("cells", {}), agent_getter)
    rr_ref, tau_ref, k_ref = dl_pooled_rr([rt[t] for t in sorted(rt)])
    rr_ag, tau_ag, k_ag = dl_pooled_rr([at[t] for t in sorted(at)])
    h3 = None
    if rr_ref is not None and rr_ag is not None:
        h3 = abs(math.log(rr_ag / rr_ref)) <= math.log(1.05) + 1e-12
    lo, hi = ref.get("ci", [None, None])
    h4 = None
    if rr_ag is not None and lo is not None:
        h4 = lo <= rr_ag <= hi
    return {
        "review": ref.get("review"),
        "cells": cells,
        "pooled": {"rr_reference_tables": rr_ref, "tau2_reference": tau_ref, "k_reference": k_ref,
                   "rr_agent_tables": rr_ag, "tau2_agent": tau_ag, "k_agent": k_ag,
                   "trials_missing_from_agent_pool": sorted(set(rt) - set(at)),
                   "published_ci": [lo, hi], "H3_within_5pct": h3, "H4_inside_published_ci": h4},
    }


def grade_all(pairs):
    reviews = [grade_review(r, a) for r, a in pairs]
    tot = {"reference_cells": 0, "filled": 0, "matched": 0}
    for g in reviews:
        for k in tot:
            tot[k] += g["cells"]["core"][k]
    acc = tot["matched"] / tot["reference_cells"] if tot["reference_cells"] else None
    prec = tot["matched"] / tot["filled"] if tot["filled"] else None
    h3s = [g["pooled"]["H3_within_5pct"] for g in reviews]
    h4s = [g["pooled"]["H4_inside_published_ci"] for g in reviews]
    return {
        "reviews": reviews,
        "core_total": dict(tot, accuracy=acc, precision=prec),
        "H1_core_accuracy_ge_0.90": (acc is not None and acc >= 0.90),
        "H2_core_precision_ge_0.95": (prec is not None and prec >= 0.95),
        "H3_all_reviews": all(h is True for h in h3s),
        "H4_all_reviews": all(h is True for h in h4s),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Grade CEST B1 extraction (pre-registered).")
    ap.add_argument("--pair", nargs=2, action="append", metavar=("REFERENCE", "AGENT"),
                    required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    pairs = []
    for rp, ap_ in a.pair:
        with open(rp, encoding="utf-8") as f:
            ref = json.load(f)
        with open(ap_, encoding="utf-8") as f:
            ag = json.load(f)
        pairs.append((ref, ag))
    res = grade_all(pairs)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print(json.dumps({k: v for k, v in res.items() if k != "reviews"}, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
