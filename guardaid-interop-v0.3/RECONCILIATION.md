# Reconciliation note — case count vs classification count

Package: `guardaid-interop-v0.3` · Version: guardaid-interop-v0.3.0
Added 21 December 2026 as an additive note on branch `guardaid-interop-v0.3`.
It corrects one tally in `results/RUN-REPORT-REFERENCE-MODEL.md`; it does
not change any case, expectation, or result. The frozen source of truth is
`cases.json` (committed in the expectations freeze, before implementation).

## The two counts count different things

- **20 executable cases** = 17 property cases (GA-01…GA-17) + 3 controls
  (PC-01 positive control; NC-01, NC-02 negative controls). All 20 were
  executed against the reference model; the run report records 20 pass,
  0 fail.
- **17 classifications** = the frozen GUARDAID verdicts, which only the 17
  GA property cases carry. The 3 controls carry no GUARDAID verdict, by
  design: they validate the harness and the model, not a GUARDAID
  property. GA-06 and GA-10 are GA property cases that also serve as
  negative controls (marked `"control": "negative"` in `cases.json`);
  each is counted once, in the 17.

## The correct frozen tally (from `cases.json`)

| Verdict | Count | Cases |
|---|---|---|
| SATISFIES | 12 | GA-01, GA-02, GA-05, GA-06, GA-07, GA-09, GA-10, GA-11, GA-12, GA-13, GA-14, GA-17 |
| PARTIALLY SATISFIES | 1 | GA-03 |
| DOES NOT SATISFY | 2 | GA-04, GA-08 (at the moment tested) |
| NOT SPECIFIED IN v0.3 | 2 | GA-15, GA-16 |
| **Total classifications** | **17** | GA-01…GA-17 |

## Correction

`results/RUN-REPORT-REFERENCE-MODEL.md` states "13 SATISFIES" and a total
of 18 classifications. **That is an error.** The frozen verdicts in
`cases.json` give 12 SATISFIES and 17 classifications in total. The extra
count most plausibly comes from GA-17, which `EXPECTATIONS.md` presents
twice — once as a case in area (iii) and again in its Controls paragraph —
and was tallied twice. No case is without a classification, and no
classification other than the double-tallied GA-17 spans more than one
case. Readers should use the tally in this note.
