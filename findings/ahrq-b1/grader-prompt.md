# CEST benchmark B1: reference-building prompt (frozen 2026-12-03)

This is the exact task given to each reference grader thread. It carries out the section
"Reference (built after the run)" of [prereg.md](prereg.md). It was committed together with the
extraction agent's outputs ([run-1/](run-1/)) and before any reference value was read. It must
not be edited after that commit.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). Apache-2.0 / CC BY 4.0.

---

You are a reference grader for a pre-registered benchmark, working alone. Your PASS letter
(A or B) is given in the message that launched you. Two graders do this task separately, so
work only from the sources below, never from memory.

**Do not open, list or read any file in `~/mv2-cest-b1/` other than the two files you write.**
The extraction agent's answers are in that folder, and you must not see them. Do not read
another grader's output. Do not open any trial report. Read only the two reviews below.

## Sources (open access, CC BY)

- **R1** (`r1-lva`): low-voltage-area-guided ablation for persistent AF, Ann Noninvasive
  Electrocardiol 2026; PMID 43046627, PMC13778602. Text:
  https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13778602/fullTextXML . Figures: the
  figure images linked from https://pmc.ncbi.nlm.nih.gov/articles/PMC13778602/ (or their
  cdn.ncbi.nlm.nih.gov image URLs).
- **R2** (`r2-colchicine`): colchicine in acute ischemic stroke, J Clin Med 2026; PMID 42739534,
  PMC13566465. Text: https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13566465/fullTextXML .
  Figures: the figure images linked from https://pmc.ncbi.nlm.nih.gov/articles/PMC13566465/ .

Look at a figure image itself, and zoom or crop it if needed. Do not guess numbers you cannot
read: leave those cells out and say why in `notes`.

## Trial ids (use exactly these)

R1: SUPPRESS-AF (Masuda 2025), SCAR-AF (Lepillier 2025), STABLE-SR (Yang B 2017), STABLE-SR-II
(Yang G 2022), ERASE-AF (Huo 2022), KAISER-2023 (Kaiser 2023), IDEAL-AF (Paul Nordin 2026),
HWANG-2021 (Hwang 2021).
R2: LODOCO (Nidorf 2013), COPS (Tong 2020), LODOCO2 (Nidorf 2020), CHANCE-3 (Li 2024),
CONVINCE (Kelly 2024).
Arms: `intervention` (R1 the LVA-guided arm; R2 colchicine), `control`, or `trial` for
trial-level fields.

## What to copy (a cell only where the review prints a value for that trial and arm)

R1:
- Tables 2-3, per arm. Patients no. -> `n_randomized`. Age -> `age_mean` if printed as a
  mean (for example "63.2 +/- 9.1"), `age_median` if printed as a median. Male ->
  `male_n` if a count is printed, else `male_pct`. LVEF -> `lvef_mean`. LAD -> `lad_mean`.
  CHA2DS2-VASc -> `cha2ds2vasc_mean`, only if it is a mean.
- Table 1, per trial. Country -> `country`. Follow-up (months) -> `followup_months`, only
  if it is a single number (ranges are skipped).
- Figure 3 (the primary AF/AT recurrence forest plot): per arm, events -> `events` and
  total -> `n_analysed`.

R2:
- Table 1, per trial. Country/Region -> `country`. Sample/Participants -> `n_total`.
- Figure 2 (the recurrent-stroke forest plot): per arm, events -> `events` and total ->
  `n_analysed`.

Copy every value **as printed, as a string**. For a mean +/- SD, copy only the mean ("63.2").
For a percentage, copy only the number ("71.4"). Keep text as printed. Do not convert, round,
compute or correct anything, even if you think the review is wrong. Note any such doubts in
`notes` instead. Also copy the review's own pooled RR and 95% CI for the primary outcome, as
printed.

## Output

Write `~/mv2-cest-b1/out/reference-r1-lva.pass<LETTER>.json` and
`~/mv2-cest-b1/out/reference-r2-colchicine.pass<LETTER>.json`, each:

```
{"review": "r1-lva", "pass": "<LETTER>", "ci": [<published lower>, <published upper>],
 "published_rr": "<as printed>",
 "cells": {"<trial_id>|<arm>|<field>": "<value as printed>", ...},
 "sources": {"<trial_id>|<arm>|<field>": "<table or figure; row label>", ...},
 "notes": ["..."],
 "urls_fetched": ["...", "..."]}
```

`ci` holds numbers. Every other value is a string. Then write
`~/mv2-cest-b1/out/REF-DONE-<LETTER>.txt` containing the end time in UTC. Do not edit or create
anything else on this machine.
