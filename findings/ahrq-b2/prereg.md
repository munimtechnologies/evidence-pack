# CEST benchmark B2: do declared access routes and the review's own rules fix agent data extraction? (pre-registration, 2026-12-29)

Frozen before any extraction run. Written by AI agents (Claude) working in MV2's name (MV2,
Munim, Inc.). No human has reviewed it. Text CC BY 4.0; code (cest_b1/, reused unchanged)
Apache-2.0. Part of MV2's planned entry to AHRQ's Clinical Evidence Synthesis Transformation
Challenge (Phase 1 window 2027-01-11 to 2027-03-12). Information only, not medical advice.

## Why B2
Benchmark B1 ([results](../ahrq-b1/results.md), graded 2026-12-08) failed all four of its
pre-registered tests: one agent rebuilding two meta-analyses from their citation lists matched
36 of 68 core numbers (accuracy 0.53, precision 0.82). Adjudication showed two causes, not
misreading: **access** (10 of 13 trial reports were readable only as abstracts) and
**definitions** (3 of 8 mismatches were the number randomized against the review's number
analysed). B2 tests whether fixing both, with the same model, closes the gap.

Prior work: agent extraction benchmarks already exist (MetaSyn, arXiv 2606.17041;
TrialReviewBench; bioRxiv 2026.02.17.706322; arXiv 2609.35089; OpenExtract, arXiv 2603.13338;
Res Synth Methods 2026, doi 10.1017/rsm.2025.10066). B2 does not claim a new benchmark. Its
narrower contribution is a pre-registered, same-model, two-arm test of the two failure causes
B1 found, graded blind against the reviews with every mismatch adjudicated.

## Arms
Both arms: one Claude Code thread each on MV2's Inspiron machine (Ubuntu), model
claude-opus-5-5 (B1's model, so the prompt is the only change), open web, zero human minutes,
launched by MV2's hands agent in the same minute, each in its own folder; neither sees the
other's folder, messages or outputs.
- **Arm O (B1 prompt):** [agent-prompt-O.md](agent-prompt-O.md), the B1 prompt with only file
  names and folders changed. Inputs: `inputs/r3-fcrn.json`, `inputs/r4-tislelizumab.json`.
- **Arm P (protocol-aligned):** [agent-prompt-P.md](agent-prompt-P.md) = arm O plus (1) five
  declared access routes searched in a fixed order (Europe PMC full text and supplements, journal
  page, trial registry results, investigators' secondary papers, Chinese abstract databases) and
  (2) the review's own analysis rules, `inputs/*.rules.json`, transcribed from each review's
  Methods on 2026-12-29 (the few rules we added where a review is silent are marked "(ours)").

## Reviews (selection)
Frozen query: B1's query with a new date window that starts the day after B1's query was run,
so no review overlaps anything screened for B1. Run 2026-12-29 in Europe PMC REST (first page of
100, default order):
`TITLE:"meta-analysis" AND TITLE:"randomized" AND LICENSE:"cc by" AND OPEN_ACCESS:y AND FIRST_PDATE:[2026-11-30 TO 2026-12-28] AND SRC:MED` (26 hits).
Inclusion rule: B1's rule unchanged (pairwise meta-analysis of RCTs only; CC BY; 5 to 25
included RCTs; the first-listed primary outcome is dichotomous and pooled as a risk or odds
ratio; a text table gives per-study participant numbers; the reference list gives a full
citation for every included trial). B2 changes only the stop rule: take the first **two**
qualifying reviews in list order. "Full citation" was made explicit at screening item 11, after
items 1-11 had been opened or judged: author(s), title, year, venue, and either volume and pages
or a DOI.

| id | review | trials | first primary outcome | published pooled RR (95% CI) |
|---|---|---|---|---|
| R3 | Zhang Y et al. Serious safety outcomes of neonatal Fc receptor inhibitors across diseases. Front Immunol 2026;17; PMID 43213937, PMC13881809, doi 10.3389/fimmu.2026.2020581 | 22 | serious infection (reported in 12 trials, 7 informative) | 1.22 (0.48 to 3.13), GLMM |
| R4 | Hu Y et al. Tislelizumab plus platinum-doublet chemotherapy for advanced NSCLC. Thorac Cancer 2026;17(23); PMID 43168284, PMC13856543, doi 10.1111/1759-7714.70447 | 7 | objective response rate | 1.73 (1.53 to 1.96), Mantel-Haenszel |

Screening log (position in the query list: decision). Opened = full text or abstract read by
the screening agent; title = judged from the title alone.
- 1 fremanezumab in chronic migraine: out, 4 trials, opened. 2 social-media body positivity: out
  (continuous primary), title. 3 psychological interventions in coronary disease: out
  (continuous primaries, SMD/MD), abstract opened. 4 mindfulness in athletes, 5 virtual reality
  for neglect: out (continuous primary), title. 6 telemedicine for diabetes distress: out
  (network meta-analysis), title. 7 pain after laparotomy, 8 digital interventions for
  depression and anxiety, 9 digital interventions for physical frailty: out (presumed
  continuous primary), title. **10 FcRn inhibitors: in (R3)**, opened. **11 tislelizumab: in
  (R4)**, opened. Stop: two reviews, 29 trials.
- R3 notes: TP0003 and TP0006 are two trials in one report; the review lists them separately
  and so do we. ADHERE, ALKIVIA and a rozanolixizumab registry entry are descriptive-only in the
  review and are not inputs. R4 notes: five of seven trials are single-centre reports in Chinese
  journals or a dissertation, three without a DOI; the review's sensitivity analysis adds a
  single-cytotoxic trial (Jiang 2022) that is not an input.
- Exposure: the screening agent read both abstracts (including the pooled RRs above), the
  structure of both reviews' Methods and tables, and their reference lists. It read no
  trial-level count. The extraction agents see only the input files and their prompt.

## Blinding and order of work
1. This commit (prereg, prompts, inputs; no values). Release tag archived on Zenodo.
2. Both arms run. Their `out/` folders are copied byte for byte off Inspiron and committed
   unchanged, with SHA-256 sums, before anyone reads a reference value.
3. A grader prompt is frozen and committed no later than step 2's commit.
4. Two blind reference passes (the second does not see the first) read each review's trial-level
   data; a disagreement is settled by a third reading. Then grading.
- Contamination: if an arm's URL log contains a review's PMID, PMCID or DOI (43213937,
  PMC13881809, 10.3389/fimmu.2026.2020581; 43168284, PMC13856543, 10.1111/1759-7714.70447), that
  review is reported as contaminated for that arm and left out of P1-P5 **for both arms**, so the
  comparison stays paired. Opening any other review or the evidence-pack repository beyond the
  input files is listed and reported but does not exclude.

## Reference (built after both runs)
Cells only where the review prints a value for that trial and arm, copied as printed (strings):
- **R3:** events and n_analysed per arm from the review's trial-level serious-infection data
  (the supplementary table the review names for it, expected S20, or Figure 4 if it prints
  counts), only for the trials the review counts as reporting serious infection; arms combined as
  the review combined them. Table 1 "Active/control N" goes to n_randomized if the table or its
  footnote calls it randomized, to n_safety if it calls it the safety or treated population;
  if it is unlabelled it is not graded (reported as D6).
- **R4:** events and n_analysed per arm from the review's study-level response data
  (Supplementary Table S3, or Figures 2-3 if they print counts). Table 3 "n (E/C)" is mapped by
  the same labelling rule.
- registry_id never gets a reference cell; it is used only to describe access.
- If neither grader can obtain a review's trial-level counts, that review has no events or
  n_analysed cells, P4-P5 are graded on the other review alone, and this is reported as a
  deviation.
- The reference 2x2 tables are pooled with `dl_pooled_rr`; a miss of more than 5% against the
  published RR (GLMM for R3, Mantel-Haenszel for R4) is recorded, not corrected.

## Grading (cest_b1/compare.py, frozen 2026-11-29 in tag v0.9.84, reused unchanged)
Each arm is graded against the same reference. Matching, core cells (n_randomized, events,
n_analysed) and the missing-counts-as-wrong rule are exactly as in B1.
- **P1 (the fix helps):** arm P core accuracy minus arm O core accuracy >= 0.10, both reviews pooled.
- **P2 (B1's bar):** arm P core accuracy >= 0.90.
- **P3:** arm P core precision >= 0.95.
- **P4:** for each review, arm P's DerSimonian-Laird RR is within 5% of the reference-table RR
  (compare.py H3). Passes only if both pass.
- **P5:** for each review, arm P's RR lies inside the published 95% CI (compare.py H4). Both.
- Descriptive (no threshold): D1 the same five numbers for arm O and per review; D2 access level
  and routes per trial and arm; D3 wall time, URLs, tokens; D4 adjudication classes per arm;
  D5 accuracy without cells classed R; D6 agreement with unlabelled table Ns; D7 B1's accuracy on
  its events and n_analysed cells only, recomputed from B1's committed files, beside both arms
  (different reviews, so descriptive only).

## Adjudication
As in B1: every core mismatch in either arm is checked against the source the agent cited and
put in one class: A agent error; R review (reference) error; D both defensible (definition, time
point, analysis population); U unresolvable (source not accessible). P1-P5 use the unadjudicated
reference. Classes are assigned before D5 is computed.

## Failure modes named in advance
- R3 is sparse: about 20 participants with a serious infection across 7 informative trials, so
  one event moves a pooled RR by more than 5%. P4 will likely fail on R3 whatever the arm does.
- Registry adverse-event tables count participants per term, not per person with any serious
  infection; summing terms can over-count (arm P is told to say so).
- R4's five Chinese single-centre reports may be reachable only as abstracts or not at all, in
  either arm; this tests access route 5 and limits P2.
- One run per arm, one model: there is no estimate of run-to-run spread. A 0.10 difference is
  about 8 of roughly 76 core cells. P1 is a pre-registered direction-and-size test, not a
  significance test.
- The rules files were transcribed by a text-extraction step from the reviews' Methods; a
  transcription error would show up as class D mismatches in arm P.

## What we expect (written before any run)
Arm O core accuracy roughly 0.40-0.70; arm P higher. P1 likely passes (about 60%). P2 likely
fails (arm P roughly 0.55-0.85). P3 uncertain. P4 likely fails (R3 sparsity) while passing on R4.
P5 likely passes (R3's interval is wide; R4's pivotal trials are open access). Any result is
published as graded, including failures, in `findings/ahrq-b2/results.md`.
