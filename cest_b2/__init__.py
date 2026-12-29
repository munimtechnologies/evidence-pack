# SPDX-License-Identifier: Apache-2.0
"""CEST benchmark B2: two-arm (B1 prompt vs protocol-aligned prompt) agent extraction test.

Pre-registered in findings/ahrq-b2/prereg.md. This package is committed before either arm runs:
checks.py verifies copied arm outputs against Inspiron's SHA-256 sums and applies the prereg's
contamination rule; grade.py computes P1-P5 with the frozen cest_b1 grader (compare.py, merge.py),
reused unchanged. Standard library only.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.).
"""

__version__ = "0.1.0"
