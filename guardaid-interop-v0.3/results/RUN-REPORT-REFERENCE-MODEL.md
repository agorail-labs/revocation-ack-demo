# Run report — reference model (author's own run)

- System: reference MODEL of the GUARDAID v0.3 description in
  `src/guardaid_model.py` — not GUARDAID, not VITRIXY code.
- Reporter: Arjun Garg (package author) · Date: 2026-12-21
- Package version: guardaid-interop-v0.3.0
- Result: **20 of 20 cases pass** — GA-01…GA-17 (17), PC-01 positive
  control (1), NC-01/NC-02 negative controls (2); 0 fail.
- Machine-readable report: `run-report-reference-model.json` (same folder).
- Headline divergences from the frozen expectations: none. The frozen
  GUARDAID verdicts stand as written in `cases.json`: 13 SATISFIES,
  1 PARTIALLY SATISFIES (GA-03), 2 DOES NOT SATISFY at the moment tested
  (GA-04, GA-08 — both are limits of any record-only design, recorded
  neutrally), 2 NOT SPECIFIED IN v0.3 (GA-15, GA-16; model results only).
- Reproduce: see the commands in `../EXPECTATIONS.md`.
