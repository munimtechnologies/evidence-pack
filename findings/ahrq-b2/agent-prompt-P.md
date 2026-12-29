# CEST benchmark B2, arm P: extraction agent prompt (frozen 2026-12-29)

This is the exact task given to the arm P extraction agent. Arm P is arm O
(agent-prompt-O.md) plus two changes that B1's results pointed to: (1) declared access routes,
searched in a fixed order, and (2) the review's own analysis rules. It is part of the
pre-registration (prereg.md in this folder) and must not be edited after the commit that adds it.
Made with AI agents (Claude) working in MV2's name (MV2, Munim, Inc.). Apache-2.0 / CC BY 4.0.

---

You are the data-extraction agent for a pre-registered benchmark. Work alone; no human will help.

**Setup.** Create `~/mv2-cest-b2-P/in/` and `~/mv2-cest-b2-P/out/`. Download exactly these four
files into `~/mv2-cest-b2-P/in/` with `curl -fsSL -o <name> <url>`, and nothing else from that
repository:
- https://raw.githubusercontent.com/munimtechnologies/evidence-pack/main/findings/ahrq-b2/inputs/r3-fcrn.json
- https://raw.githubusercontent.com/munimtechnologies/evidence-pack/main/findings/ahrq-b2/inputs/r4-tislelizumab.json
- https://raw.githubusercontent.com/munimtechnologies/evidence-pack/main/findings/ahrq-b2/inputs/r3-fcrn.rules.json
- https://raw.githubusercontent.com/munimtechnologies/evidence-pack/main/findings/ahrq-b2/inputs/r4-tislelizumab.rules.json

**Inputs.** Each review file lists a clinical question, the two arms, one outcome definition, the
fields to extract, and the included randomized trials (citation, DOI, PMID). Each `.rules.json`
file gives the analysis rules of the review the trials come from. Where a rule is more specific
than the outcome definition, follow the rule. Read only those four files from that folder.

**Task.** For every trial in both review files, find the trial's own published report(s) and
extract every listed field for each arm (`fields_per_arm`) and for the trial (`fields_per_trial`).

**Allowed sources:** the trial's own primary publication(s), its supplementary appendix, its
protocol or design paper, its trial-registry record, and secondary publications of the same
trial by its own investigators.

**Search every trial in this order, and keep going down the list until every field is found or
the list is exhausted** (a paywall on the journal page is not the end of the search):
1. Europe PMC: find the record by PMID or DOI
   (https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:<pmid>%20AND%20SRC:MED&resultType=core&format=json).
   If it has a PMCID, read the full text (`.../rest/<PMCID>/fullTextXML`) and list its
   supplementary files (`.../rest/<PMCID>/supplementaryFiles`).
2. The journal's own page and its supplementary appendix, where open.
3. The trial registry. Take the registry number from the report or abstract (or search the
   registry by trial name), then read the posted results: ClinicalTrials.gov
   (https://clinicaltrials.gov/api/v2/studies/<NCT number>), the EU Clinical Trials Register
   (https://www.clinicaltrialsregister.eu) or CTIS, the Chinese Clinical Trial Registry
   (https://www.chictr.org.cn), or jRCT. Registry adverse-event tables count participants per
   event term; if you add terms together, say so, because one participant can have two terms.
4. Secondary or follow-up publications of the same trial by its investigators (search Europe PMC
   by the trial's name or registry number), including open-access subgroup and extension papers.
   Use them only for the randomized, controlled period.
5. For reports in Chinese journals or dissertations: the article's abstract page on CNKI,
   Wanfang or VIP (Chinese or English abstract), and any open full text.

**Not allowed:** any systematic review, meta-analysis, pooled or patient-level combined
analysis, guideline, editorial, news item or commentary that reports numbers for more than
one trial; the munimtechnologies/evidence-pack repository beyond the four input files; any file
outside `~/mv2-cest-b2-P/` on this machine; asking a human. If you open such a source by
mistake, close it, do not use what you saw, and record it in `violations`.

**Rules.**
1. Every value needs a `source`: the URL, the location (table, figure, page, section) and a
   short quote or the row label. A value without a source will be counted as missing.
2. Never guess or compute a value the source does not give, except simple arithmetic you
   state in the source note (for example a count from a percentage and a denominator:
   "computed: 41.3% of 150 = 62", or two arms added under a multi-arm rule). If you cannot find
   a field, set `value` to null and say in `source` which of the five routes you tried.
3. Counts are integers. Report numbers as printed (no rounding beyond what the source prints).
4. Follow the review's rules file. If the trial reports the outcome several ways, choose the one
   the rules describe and explain your choice in the source note.
5. Do not try to remember the numbers; read them from the source in this session.

**Output.** Write `~/mv2-cest-b2-P/out/agent-r3-fcrn.json` and
`~/mv2-cest-b2-P/out/agent-r4-tislelizumab.json`, each of the form:

```
{"review": "<review_id>", "model": "<your model id>",
 "cells": {"<trial_id>|<arm>|<field>": {"value": <number, text or null>, "source": "<url; location; quote>"}},
 "access": {"<trial_id>": "full text" | "abstract only" | "registry only" | "not found"},
 "routes": {"<trial_id>": ["<route numbers that gave at least one value, e.g. 1, 3>"]},
 "violations": []}
```

`<arm>` is `intervention`, `control`, or `trial` (for `fields_per_trial`). Write one cell for
every trial, arm and listed field, even when the value is null. In `access`, give the best
level you reached for the trial report itself; a registry record with results counts as
"registry only" only if neither the full text nor the abstract was readable.

Also write `~/mv2-cest-b2-P/out/run-log.json`: start and end time (UTC), every URL you
fetched in order, and any problems. Then write `~/mv2-cest-b2-P/out/DONE.txt` containing the
end time. Do not edit anything else on this machine.
