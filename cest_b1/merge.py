# SPDX-License-Identifier: Apache-2.0
"""Merge two blind reference passes for CEST benchmark B1 (pre-registered double transcription).

findings/ahrq-b1/prereg.md: forest-plot numbers are transcribed twice in separate passes and a
disagreement is settled by a third reading. This module only merges: a cell both passes give
with the same printed string is kept; a cell only one pass gives is kept and listed (a rule
question, not a reading disagreement); a cell the passes read differently is left out and listed
in "conflicts" for a third reading. Standard library only.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.).
"""

import argparse
import json


def _same(x, y):
    return str(x).strip() == str(y).strip()


def merge_passes(a, b):
    ca, cb = a.get("cells", {}), b.get("cells", {})
    shared = set(ca) & set(cb)
    conflicts = sorted(k for k in shared if not _same(ca[k], cb[k]))
    cells = {}
    for k in sorted(set(ca) | set(cb)):
        if k in conflicts:
            continue
        cells[k] = ca[k] if k in ca else cb[k]
    ci_a, ci_b = a.get("ci"), b.get("ci")
    ci = list(ci_a) if (ci_a is not None and ci_a == ci_b) else [None, None]
    rr_a, rr_b = a.get("published_rr"), b.get("published_rr")
    return {
        "review": a.get("review"),
        "ci": ci,
        "published_rr": rr_a if (rr_a is not None and _same(rr_a, rr_b)) else None,
        "cells": cells,
        "conflicts": conflicts,
        "only_a": sorted(set(ca) - set(cb)),
        "only_b": sorted(set(cb) - set(ca)),
        "ci_agree": ci_a == ci_b,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Merge two CEST B1 reference passes.")
    ap.add_argument("pass_a")
    ap.add_argument("pass_b")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.pass_a, encoding="utf-8") as f:
        a = json.load(f)
    with open(args.pass_b, encoding="utf-8") as f:
        b = json.load(f)
    merged = merge_passes(a, b)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=1, sort_keys=True)
    print(json.dumps({"cells": len(merged["cells"]), "conflicts": merged["conflicts"],
                      "only_a": merged["only_a"], "only_b": merged["only_b"],
                      "ci_agree": merged["ci_agree"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
