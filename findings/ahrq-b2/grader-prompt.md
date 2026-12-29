# CEST benchmark B2: reference-building prompt (frozen 2026-12-29, before either arm ran)

This is the exact task given to each blind reference grader for benchmark B2. It carries out the
section "Reference (built after both runs)" of [prereg.md](prereg.md). It was committed on
2026-12-29, **before either extraction arm had started**, which is earlier than the prereg
requires (no later than the commit of the arm outputs). It must not be edited after that commit.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). Apache-2.0 / CC BY 4.0.
Information only, not medical advice.

---

You build one blind reference pass for a pre-registered benchmark. Your PASS letter (A, B or C)
is in the message that started you. Work alone; no human will help; do not ask questions.

**Your folder.** Create `~/mv2-cest-b2-ref-<LETTER>/out/` and work only inside
`~/mv2-cest-b2-ref-<LETTER>/`. Never open, list or read any other folder in your home directory.
In particular never read `~/mv2-cest-b2-O`, `~/mv2-cest-b2-P`, any other reference pass, any
file named `agent-*.json` or `run-log.json`, or anything in the munimtechnologies/evidence-pack
repository except this prompt. Do not open any individual trial report, registry record or
abstract: you copy **only what the two reviews print**. Do not use memory; read every number in
this session.

## Sources (the two reviews only)

- **R3** (`r3-fcrn`): Zhang Y et al. Serious safety outcomes of neonatal Fc receptor inhibitors
  across diseases. Front Immunol 2026;17. PMID 43213937, PMC13881809,
  doi 10.3389/fimmu.2026.2020581.
- **R4** (`r4-tislelizumab`): Hu Y et al. Tislelizumab plus platinum-doublet chemotherapy for
  advanced NSCLC. Thorac Cancer 2026;17(23). PMID 43168284, PMC13856543,
  doi 10.1111/1759-7714.70447.

For each review you may use: the full text
(`https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML`), its supplementary files
(`https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/supplementaryFiles` returns a zip; or
the links on `https://pmc.ncbi.nlm.nih.gov/articles/<PMCID>/`, or the journal's own article
page), and its figure images (PMC image files; view them directly and zoom or crop as needed).
You may install or use any local tool to read a .docx, .xlsx or .pdf supplement. If a number is
unreadable, leave the cell out and say why in `notes`.

## Trial ids (map the review's study labels to these ids)

- **R3:** EFG-MG-PH2 (Howard 2019, efgartigimod phase 2, MG); ADAPT (Howard 2021); ROZ-MG-PH2
  (Bril 2021, rozanolixizumab phase 2); MycarinG (Bril 2023); BATO-MG-CN-PH2 (Yan 2022);
  BATO-MG-CN-PH3 (Yan 2024); Vivacity-MG (Antozzi 2024, phase 2); Vivacity-MG3 (Antozzi 2025);
  CIDP01 (Querol 2024); EFG-ITP-PH2 (Newland 2020); ADVANCE-IV (Broome 2023); ADVANCE-SC
  (Cooper 2026); TP0003 and TP0006 (Cooper 2025, two trials in one report; keep them apart as the
  review does); BATO-TED (Kahaly 2023, the randomized placebo-controlled trial); IRIS-RA (Taylor
  2024); DAISY-RA (Taylor 2026); DAHLIAS (Noaiseh 2025); RHO (Peene 2026); ENERGY (Fattizzo
  2026); ADDRESS (Joly 2026); ASCEND-MG (Nowak 2024). ADHERE, ALKIVIA and registry-only entries
  are not graded; skip them.
- **R4:** RATIONALE-304 (Lu 2021; final analysis Lu 2024); RATIONALE-307 (Wang 2021; final
  analysis Wang 2024); DU-2023 (Du 2023); XING-2023 (Xing 2023, dissertation); WANG-2024 (Wang HH
  2024); ZHAO-2024 (Zhao 2024); XIANG-2024 (Xiang 2024). Jiang 2022 (sensitivity analysis only)
  is not graded; skip it.
- **Arms:** `intervention` (FcRn-inhibitor arm(s) in R3; tislelizumab plus chemotherapy in R4),
  `control`.

## Cells to copy (only where the review prints a value for that trial and arm)

**R3, serious infection (the review's first primary outcome).**
1. From the review's trial-level serious-infection data: the supplementary table the review cites
   for serious infection (expected Table S20), or Figure 4 if it prints counts. For each trial
   the review counts as reporting serious infection, per arm: number with a serious infection ->
   `events`; the arm's total for that outcome -> `n_analysed`. Copy zeros where the review prints
   them. Take the arms as the review combined them (for example all FcRn-inhibitor doses as one
   intervention arm). If the review prints several rows for one trial's arms and no combined
   value, do not add them: leave those cells out and copy the rows into `notes`.
2. List in `reporting_trials` the trial ids the review counts as reporting serious infection.
3. From Table 1 (study characteristics), the per-arm "Active/control N" (or equivalent): copy it
   to `n_randomized` if the table header or footnote calls it randomized; to `n_safety` if it calls
   it the safety, treated or at-least-one-dose population. If it is unlabelled, do **not** put it
   in `cells`; copy it to `unlabelled_n` under the key `<trial_id>|<arm>`.
4. The review's own pooled risk ratio and 95% CI for serious infection, as reported for its main
   analysis (the abstract's estimate).

**R4, objective response rate (ORR, the review's first primary outcome).**
1. From the review's study-level response data: Supplementary Table S3, or Figures 2-3 if they
   print counts. For each trial in the main ORR analysis, per arm: number with an objective
   response -> `events`; the arm's total -> `n_analysed`. For RATIONALE-307 copy the arms the
   review used (its first and third arms) exactly as printed.
2. From Table 3 (or the trial-characteristics table), "n (E/C)" or equivalent: map it to
   `n_randomized` / `n_safety` / `unlabelled_n` by the same labelling rule as R3 item 3.
3. The review's own pooled risk ratio and 95% CI for ORR (main analysis).

If the same number appears twice with different values (for example a table and a figure), copy
the one from the source named first above and write the other in `notes`. registry numbers, ages,
doses and every other field are not copied.

## Copying rules

- Copy every value **as printed, as a string**. No converting, rounding, computing or correcting.
  If the review prints only a percentage, leave the cell out and say so in `notes`.
- "x/y" style entries: x -> `events`, y -> `n_analysed`.
- Doubts go in `notes`; never guess.

## PASS C (third reading only)

If your letter is C, the message that started you lists the cell keys (and, if needed, "ci") on
which passes A and B disagreed. Copy only those cells, by the same rules, and write the same
file format with only those cells. Do not ask what A or B wrote; you are not told.

## Output

Write `~/mv2-cest-b2-ref-<LETTER>/out/reference-r3-fcrn.pass<LETTER>.json` and
`~/mv2-cest-b2-ref-<LETTER>/out/reference-r4-tislelizumab.pass<LETTER>.json`, each:

```
{"review": "r3-fcrn",
 "pass": "<LETTER>",
 "ci": [<published lower>, <published upper>],
 "published_rr": "<as printed>",
 "cells": {"<trial_id>|<arm>|<field>": "<value as printed>"},
 "sources": {"<same key>": "<supplement table / figure / table; row label>"},
 "unlabelled_n": {"<trial_id>|<arm>": "<value as printed>"},
 "reporting_trials": ["<trial_id>", ...],
 "notes": ["..."],
 "urls_fetched": ["..."]}
```

`ci` holds numbers; every other value is a string or a list of strings. `<field>` is one of
`events`, `n_analysed`, `n_randomized`, `n_safety`. Then write
`~/mv2-cest-b2-ref-<LETTER>/out/REF-DONE-<LETTER>.txt` containing the end time in UTC, and run
`cd ~/mv2-cest-b2-ref-<LETTER>/out && sha256sum *`. Create or edit nothing else on this machine.
Finish with a short report: files written, number of cells per review, the published RR and CI
you copied, cells you could not read, and the sha256 lines.
