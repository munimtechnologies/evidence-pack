# CEST benchmark B1: results (graded 2026-12-08)

Pre-registration: [prereg.md](prereg.md) (frozen 2026-11-29). Agent outputs: [run-1/](run-1/)
(committed 2026-12-03, before any reference value was read). Reference passes A and B:
run-1/reference-*.pass{A,B}.json. Machine-readable results: [results.json](results.json).
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). No human expert has
checked this. Text CC BY 4.0; code Apache-2.0. Information only, not medical advice.

## Summary

One AI agent (claude-opus-5-5, one MT Code thread, no human input, 12 minutes, 66 URLs) got only
the citation lists of two CC BY 2026 meta-analyses (R1: low-voltage-area ablation for persistent
AF, 8 RCTs; R2: colchicine after stroke, 5 RCTs). It had to find the trials on the open web and
extract arm-level data. **All four pre-registered hypotheses failed.** The agent filled 44 of the
68 core numbers the reviews print and matched 36 (accuracy 0.53, precision 0.82). Its pooled
risk ratio was within 3.6% of the reference for R2 but 24% too low for R1, where it could build
only 3 of 8 two-by-two tables.

The mismatches tell a different story from the scores. Of the 8 core numbers where the agent
disagreed with the review, **1 is a clear agent error**. Three are a different analysis
population: the agent reported the number randomized, the review printed the number analysed.
Four cannot be resolved without paywalled trial reports. In each of those, the agent's number
matches what the open-access trial abstract or the investigators' own open-access secondary
analysis prints. What decided the result was access, not misreading: 10 of 13 trial reports
were readable only as abstracts, and the agent left 24 of 68 core cells empty instead of
guessing.

## Hypotheses (graded exactly as pre-registered, on the unadjudicated reference)

| | Pre-registered test | Result | Expected before the run |
|---|---|---|---|
| H1 | core accuracy >= 0.90 (both reviews) | **0.529** (36/68): fail | fail (0.6-0.85) |
| H2 | core precision >= 0.95 | **0.818** (36/44): fail | pass |
| H3 | agent-table DL RR within 5% of reference-table DL RR, each review | R1 0.585 vs 0.770 (-24.1%): fail; R2 0.882 vs 0.851 (+3.6%): pass. **Fail** | - |
| H4 | agent-table RR inside the review's published 95% CI, each review | R1 0.585 outside 0.65-0.91: fail; R2 0.882 inside 0.65-1.12: pass. **Fail** | R2 pass, R1 uncertain |

H2 failed even though we expected it to pass. H1 came in below our expected range.

## Reference

The two blind passes read both reviews' tables and forest-plot images (from PMC's open-access
image files, because the PMC article pages returned a captcha). They agreed on every cell both
copied: 0 conflicts, so no third reading was needed. One rule difference: for IDEAL-AF, the review
prints LVEF and LAD in a row labelled "mean (SD)" with a footnote saying they are medians. Pass A
left these 4 cells out; pass B copied them under the literal field mapping. The merged reference
keeps them. They are secondary cells, the agent left them empty, and H1-H4 do not change. Pooling
the reference tables with DerSimonian-Laird gives 0.770 (R1; published REML 0.77) and 0.851 (R2;
published Paule-Mandel/HKSJ 0.86). Both are within 5%, so the reference reproduces the reviews.

## D4 adjudication of every core mismatch

| Cell | Agent | Review | Class | Why |
|---|---|---|---|---|
| SUPPRESS-AF control n_randomized | 172 | 171 | D | 172 randomized, 1 excluded as ineligible; the review prints the analysed 171 |
| STABLE-SR-II intervention n_randomized | 150 | 134 | D | Abstract: 300 randomized, 150 per arm; the review prints the analysed 134/142 |
| STABLE-SR-II control n_randomized | 150 | 142 | D | as above |
| IDEAL-AF intervention events | 33 | 38 | U | 102 - 69 arrhythmia-free (JAMA abstract, primary endpoint after 1-2 procedures); the review's count is not traceable without the paywalled report |
| IDEAL-AF control events | 67 | 73 | U | 107 - 40, same source |
| CONVINCE intervention events | 108 | 103 | U | Sum of "all ischaemic stroke" ITT rows in the investigators' open-access analysis (PMC13109098); 103 does not appear there; the Lancet report is paywalled |
| CONVINCE control events | 136 | 131 | U | same |
| CONVINCE control n_analysed | 1574 | 1575 | A | The agent quoted the ITT 1575 but used the sub-analysis's 1574 |

Classes: A agent error 1, R review error 0, D both defensible 3, U unresolvable 4.
**D5** (accuracy without reference errors) = 0.529, the same as H1, because nothing was classed R.
Descriptive only: counting D as defensible, precision would be 39/44 = 0.886.

## D1-D3

- D1 secondary cells (baseline characteristics, country, follow-up, n_total): 40 of 96 matched
  (0.417), precision 40/46 (0.870). The 6 misses: 4 country labels ("multinational" for
  ERASE-AF, LODOCO2 and CONVINCE, where the review prints Germany, Australia/Netherlands and "13
  European countries and Canada"; "China" from the registry for STABLE-SR, where the review lists
  four countries), the CONVINCE total randomized (3154) where the review prints the ITT 3144, and
  KAISER's mean follow-up of 17.64 months where the review prints 12.
- D2 access: full text 3 trials (SUPPRESS-AF, HWANG-2021, CHANCE-3); abstract only 10; not found
  0. In 2 abstract-only trials, the agent found the events in the investigators' open-access
  secondary analyses (LODOCO2, CONVINCE).
- D3 cost: 12.0 minutes wall time, 66 URLs, tokens not reported, 0 human minutes.

## Things the graders noticed in the reviews (not graded)

- R1 ERASE-AF: Table 2 prints 161/163 patients and Figure 3 uses 153/150.
- R1 Lepillier 2025: RR 1.11 in Figure 3 and 1.12 in the text.
- R2 COPS: control strokes are 6/399 in Table 1 and 5/399 in Figure 2.

## What it means for the AHRQ entry

On open-web access alone, an unsupervised agent cannot replace a reviewer's data extraction. It
abstains honestly, but abstentions break the pooled result whenever the missing trials carry
weight (R1). Its filled numbers were faithful to the sources it cited. Most disagreements came
from which population or definition each side chose, which a protocol can fix in advance. The
next benchmark (B2) should therefore test two things separately: (1) access, by adding
ClinicalTrials.gov posted results and open-access secondary analyses as declared sources; and
(2) definition alignment, by giving the agent the review's analysis population rule. B2 will be
pre-registered on the reserve reviews before any run.

## Limits and disclosures

Two reviews, 13 trials: one review dominated by a large, fully open trial (R2) and one by
paywalled ones (R1). Single run, single model. The reference is the reviews' printed numbers,
which can be wrong; 4 mismatches stay unresolved. On 2026-12-03, after the agent's outputs were
final and committed, the run agent that set up grading read R2's Table 1 text while scoping. The
reference values come only from the two blind grader passes. The grading was computed by hand
and re-checked by `cest_b1/test_b1_run1.py`, which reruns the frozen `compare.py` on the
committed files before this commit is allowed.
