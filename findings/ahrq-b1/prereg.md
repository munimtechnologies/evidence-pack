# CEST benchmark B1: can an unsupervised agent extract trial data as well as a published review? (pre-registration, 2026-11-29)

Frozen before any extraction run. Written by AI agents (Claude) working in MV2's name (MV2,
Munim, Inc.). No human has reviewed it. Text CC BY 4.0; code (cest_b1/) Apache-2.0.
Part of MV2's planned entry to AHRQ's Clinical Evidence Synthesis Transformation Challenge
(Phase 1 window 2027-01-11 to 2027-03-12), which asks for a prototype demonstration or benchmark.

## Question
Given only the citation list of a recent meta-analysis, can one AI agent working alone find the
included trials and extract their arm-level data accurately enough to rebuild the pooled
result? The reference is the published review's own data, and every disagreement is later
checked against the trial report, because a published review can be wrong too.

## Reviews (selection)
Frozen query, run 2026-11-29 in Europe PMC REST (first page of 100, default order):
`TITLE:"meta-analysis" AND TITLE:"randomized" AND LICENSE:"cc by" AND OPEN_ACCESS:y AND FIRST_PDATE:[2026-07-01 TO 2026-11-29] AND SRC:MED` (501 hits).
Inclusion rule, applied in list order: pairwise (not network) meta-analysis of RCTs only; CC BY;
5 to 25 included RCTs; the first-listed primary outcome is dichotomous and pooled as a risk or
odds ratio; a text table gives per-study participant numbers; the review's reference list gives
a full citation for every included trial. Stop once the included trials total at least 12.
Both reviews were published after the extraction model's training cutoff, so the model cannot
have memorised the reviews' tables.

| id | review | trials | primary outcome | published pooled RR (95% CI) |
|---|---|---|---|---|
| R1 | Low-voltage-area-guided ablation for persistent AF, Ann Noninvasive Electrocardiol 2026; PMID 43046627, PMC13778602 | 8 | AF/AT recurrence | 0.77 (0.65 to 0.91) |
| R2 | Colchicine in acute ischemic stroke, J Clin Med 2026; PMID 42739534, PMC13566465 | 5 | recurrent stroke | 0.86 (0.65 to 1.12) |

Screening log (position in the query list: decision). Opened = full text read by the
screening agent; title = judged from the title alone.
- 1 placebo-response review: out (no two-arm comparison), title. 2 whole grain: out, 87 trials, opened.
  3 enlicitide: out, 3 trials, opened. **4 LVA ablation: in (R1)**, opened. 5 alteplase: out
  (non-randomized studies included), title. 6 laser network MA: out, title. 7 erratum: out, title.
  8 digital insomnia: out (continuous primary), title. 9 heart-failure sex differences: out,
  139 trials, opened. 10 pertuzumab: out (hazard-ratio primary), opened. 11 methadone: out
  (continuous primary), opened. 12-15 telmisartan, psoriasis apps, nursing-student depression,
  acupuncture after thrombolysis: out (continuous primary), title. **16 colchicine: in (R2)**,
  opened. 17 ischemic preconditioning: out (continuous), title. 18 semaglutide skin: out, 31
  trials, opened. 19 minocycline in stroke: out, opened; design qualifies but the reference list
  served by Europe PMC lacks full citations for 5 of its 9 trials.
- Stop: R1 + R2 = 13 trials. Also opened while screening, before the stop rule was written:
  21 prurigo nodularis (11 RCTs, would qualify) and 22 intravascular imaging (18 RCTs, would
  qualify): kept as reserves for a later B1b; and BJS Open's intrawound vancomycin review
  (22 RCTs), opened first to see where per-study event counts are printed. Honest note: the
  inclusion rule was written after opening those reviews and items 2-4, so it is shaped by
  what recent reviews print (participants in text tables, events mostly only in forest-plot
  images).

## Blinding
- The extraction agent sees only `inputs/r1-lva.json`, `inputs/r2-colchicine.json` (question,
  arms, outcome definition, field list, trial citations; **no values**) and `agent-prompt.md`.
  It is told not to open any review or meta-analysis, and every URL it opens is logged.
- The reference files are built only after the agent's outputs are copied off the machine and
  committed to this repository unchanged.
- Contamination check: if the run log contains either review's PMID, PMCID or DOI
  (10.3390/jcm15176528 for R2; any URL containing 43046627 or PMC13778602 for R1), that review is
  reported as contaminated and left out of H1-H4. Opening any other review is listed and
  reported but does not exclude.

## Extraction run
One Claude Code thread on MV2's Inspiron machine (Ubuntu), model claude-opus-5-5, launched by
MV2's hands agent with the single instruction to follow `agent-prompt.md`; no human input during
the run; network access to the open web. Logged: model, start and end time, every URL, tokens if
the thread reports them. Human minutes: zero by design.

## Reference (built after the run)
A separate grader thread reads each review and writes `reference-<review>.json` in the format of
`cest_b1/compare.py`, with a cell only where the review prints a value for that trial and arm:
- R1: Tables 2-3 per arm: Patients no. -> n_randomized; Age -> age_mean or age_median (as the
  review prints it); Male -> male_n if a count is printed, else male_pct; LVEF -> lvef_mean;
  LAD -> lad_mean; CHA2DS2-VASc -> cha2ds2vasc_mean (only if a mean). Table 1: Country ->
  country; Follow-up (months) -> followup_months (single numbers only). Figure 3 (primary forest
  plot): events and n_analysed per arm.
- R2: Table 1: Country/Region -> country; Sample/Participants -> n_total. Figure 2 (recurrent
  stroke forest plot): events and n_analysed per arm.
- Values are copied as printed (strings), e.g. "63.2" from "63.2 +/- 9.1". Ranges are not graded.
- Forest-plot numbers are transcribed twice in separate passes (the second pass does not see
  the first); a disagreement is settled by a third reading. The reference 2x2 tables are then
  pooled with `dl_pooled_rr`; if that misses the review's published RR by more than 5%, it is
  recorded, not corrected (the review used REML or Paule-Mandel with HKSJ, we use DL).

## Grading (cest_b1/compare.py, frozen with this file)
- A cell is a match if the agent gave a value with a source and the value equals the printed
  reference within half a unit of the reference's last printed digit (counts must be exact);
  text cells match after case and space folding. A value without a source counts as missing.
- **Core cells** = n_randomized, events, n_analysed. All other cells are secondary.
- **H1:** core accuracy (matched / reference core cells, missing = wrong) >= 0.90, both reviews pooled.
- **H2:** core precision (matched / core cells the agent filled) >= 0.95.
- **H3:** for each review, the DerSimonian-Laird pooled RR from the agent's 2x2 tables is within
  5% of the RR from the reference 2x2 tables (|ln ratio| <= ln 1.05). Passes only if both pass.
- **H4:** for each review, the agent-table RR lies inside the review's published 95% CI. Both.
- Descriptive (no threshold): D1 secondary accuracy and precision; D2 access level per trial
  (full text / abstract only / registry / not found); D3 wall time and tokens; D4 adjudication
  (below); D5 accuracy with cells adjudicated as reference errors removed.

## Adjudication
Every core mismatch is checked against the source the agent cited (and the trial report) and
put in one class: A agent error; R review (reference) error; D both defensible (definition,
time point, analysis population); U unresolvable (source not accessible). H1-H4 are graded on the
unadjudicated reference; D4 and D5 report the classes. Classes are assigned before D5 is computed.

## Failure modes named in advance
- Paywalls: several reports (NEJM, Lancet, JACC, Heart Rhythm, Circulation journals, NEJM
  Evidence) may be readable only as abstracts, which often omit per-arm counts. This lowers H1 and
  should not lower H2 if the agent abstains honestly.
- Definitions: AF/AT recurrence (blanking, on/off drugs, monitoring) and "stroke" in coronary
  trials (any vs ischaemic) leave room for defensible differences (class D).
- Forest-plot transcription by the grader can be wrong; double transcription limits this.
- Memory: the model may recall trial numbers from training; the source rule makes it cite
  them, and adjudication checks the cited location.

## What we expect (written before the run)
H2 likely passes. H1 likely fails (expected core accuracy roughly 0.6-0.85, mainly from
paywalled reports). H4 likely passes for R2 (wide CI); R1 is uncertain. Any result is published
as graded, including failures, in `findings/ahrq-b1/results.md`.
