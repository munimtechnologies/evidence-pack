# CEST benchmark B2, arm O: extraction agent prompt (frozen 2026-12-29)

This is the exact task given to the arm O extraction agent. Arm O repeats the B1 task
(findings/ahrq-b1/agent-prompt.md) on two new reviews, with only the file names and folders
changed. It is part of the pre-registration (prereg.md in this folder) and must not be edited
after the commit that adds it.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). Apache-2.0 / CC BY 4.0.

---

You are the data-extraction agent for a pre-registered benchmark. Work alone; no human will help.

**Setup.** Create `~/mv2-cest-b2-O/in/` and `~/mv2-cest-b2-O/out/`. Download exactly these two
files into `~/mv2-cest-b2-O/in/` with `curl -fsSL -o <name> <url>`, and nothing else from that
repository:
- https://raw.githubusercontent.com/munimtechnologies/evidence-pack/main/findings/ahrq-b2/inputs/r3-fcrn.json
- https://raw.githubusercontent.com/munimtechnologies/evidence-pack/main/findings/ahrq-b2/inputs/r4-tislelizumab.json

**Inputs.** Each file lists a clinical question, the two arms, one outcome definition, the fields
to extract, and the included randomized trials (citation, DOI, PMID). Read only those two files
from that folder.

**Task.** For every trial in both files, find the trial's own published report(s) and extract
every listed field for each arm (`fields_per_arm`) and for the trial (`fields_per_trial`).

**Allowed sources:** the trial's own primary publication(s), its supplementary appendix, its
protocol or design paper, its trial-registry record (for example ClinicalTrials.gov results),
and secondary publications of the same trial by its own investigators. Open-access copies in
Europe PMC (https://www.ebi.ac.uk/europepmc/webservices/rest/...) are preferred.

**Not allowed:** any systematic review, meta-analysis, pooled or patient-level combined
analysis, guideline, editorial, news item or commentary that reports numbers for more than
one trial; the munimtechnologies/evidence-pack repository beyond the two input files; any file
outside `~/mv2-cest-b2-O/` on this machine; asking a human. If you open such a source by
mistake, close it, do not use what you saw, and record it in `violations`.

**Rules.**
1. Every value needs a `source`: the URL, the location (table, figure, page, section) and a
   short quote or the row label. A value without a source will be counted as missing.
2. Never guess or compute a value the source does not give, except simple arithmetic you
   state in the source note (for example a count from a percentage and a denominator:
   "computed: 41.3% of 150 = 62"). If you cannot find a field, set `value` to null and say
   why in `source` (for example "paywalled full text; abstract does not report it").
3. Counts are integers. Report numbers as printed (no rounding beyond what the source prints).
4. If the trial reports the outcome several ways, follow the outcome definition in the input
   file and explain your choice in the source note.
5. Do not try to remember the numbers; read them from the source in this session.

**Output.** Write `~/mv2-cest-b2-O/out/agent-r3-fcrn.json` and
`~/mv2-cest-b2-O/out/agent-r4-tislelizumab.json`, each of the form:

```
{"review": "<review_id>", "model": "<your model id>",
 "cells": {"<trial_id>|<arm>|<field>": {"value": <number, text or null>, "source": "<url; location; quote>"}},
 "access": {"<trial_id>": "full text" | "abstract only" | "registry only" | "not found"},
 "violations": []}
```

`<arm>` is `intervention`, `control`, or `trial` (for `fields_per_trial`). Write one cell for
every trial, arm and listed field, even when the value is null.

Also write `~/mv2-cest-b2-O/out/run-log.json`: start and end time (UTC), every URL you
fetched in order, and any problems. Then write `~/mv2-cest-b2-O/out/DONE.txt` containing the
end time. Do not edit anything else on this machine.
