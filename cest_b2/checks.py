# SPDX-License-Identifier: Apache-2.0
"""Integrity checks for CEST benchmark B2 run outputs (pre-registered, findings/ahrq-b2/prereg.md).

- parse_sums / verify_folder: the arm outputs are copied off Inspiron byte for byte; Inspiron's
  `sha256sum *` lines are kept in SHA256SUMS.txt next to them, and the copies must match.
- contamination: if an arm's URL log contains a review's PMID, PMCID or DOI, that review is
  contaminated for that arm and is left out of P1-P5 for both arms (prereg, "Blinding").
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). Standard library only.
"""

import hashlib
import os
import re
from urllib.parse import unquote

SUMS_NAME = "SHA256SUMS.txt"

REVIEW_IDS = {
    "r3-fcrn": ("43213937", "PMC13881809", "10.3389/fimmu.2026.2020581"),
    "r4-tislelizumab": ("43168284", "PMC13856543", "10.1111/1759-7714.70447"),
}


def parse_sums(text):
    """Parse `sha256sum` output ("<hex>  <name>" or "<hex> *<name>") into {name: hex}."""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        digest, name = parts[0].lower(), parts[1].strip()
        if name.startswith("*"):
            name = name[1:]
        if re.fullmatch(r"[0-9a-f]{64}", digest):
            out[name] = digest
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def verify_folder(folder, sums):
    """Compare every file in `folder` (except SHA256SUMS.txt) with `sums`."""
    present = sorted(n for n in os.listdir(folder)
                     if n != SUMS_NAME and os.path.isfile(os.path.join(folder, n)))
    missing = sorted(n for n in sums if n not in present)
    extra = [n for n in present if n not in sums]
    mismatch = [n for n in present if n in sums and sha256_file(os.path.join(folder, n)) != sums[n]]
    return {"ok": not (missing or extra or mismatch), "missing": missing,
            "extra": extra, "mismatch": mismatch, "checked": len(present)}


def _pattern(ident):
    if ident.startswith("10."):
        return re.compile(re.escape(ident.lower()) + r"(?![0-9a-z])")
    return re.compile(r"(?<![0-9])" + re.escape(ident.lower()) + r"(?![0-9])")


def contamination(text, review_ids=None):
    """Return {review_id: [identifiers found]} for every review whose identifiers occur in text.

    The text is URL-decoded and lower-cased first, so "10.1111%2F1759-7714.70447" and
    "pmc13856543" count. Numeric ids must not be part of a longer number.
    """
    ids = REVIEW_IDS if review_ids is None else review_ids
    t = unquote(text or "").lower()
    out = {}
    for review, idents in sorted(ids.items()):
        found = [i for i in idents if _pattern(i).search(t)]
        if found:
            out[review] = found
    return out
