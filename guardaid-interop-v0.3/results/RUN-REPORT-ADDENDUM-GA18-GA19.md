# Run report — addendum GA-18 / GA-19 (reference model)

- System: reference MODEL of the GUARDAID v0.3 description in
  `src/guardaid_model.py` — not GUARDAID, not VITRIXY code.
  **GUARDAID itself has NOT run this package.**
- Reporter: Arjun Garg (package author) · Date: 2026-12-21
- Expectations: frozen in `EXPECTATIONS-ADDENDUM-GA18-GA19.md`,
  committed (0439d5c) before the implementing code.
- Result: **GA-18 pass, GA-19 pass**; full suite now 22 of 22
  (original 20 unchanged and still passing, plus these two).
  Machine-readable: `run-report-reference-model.json` (same folder).
- GA-18: period still open (cancellation received t=1002, no seal
  yet): claim query returns not_found; the principal holds no
  evidence before the covering seal. Frozen GUARDAID verdict:
  NOT SPECIFIED IN v0.3.
- GA-19: the claim-query export carries no response-level signature
  field; offline verification succeeds only via the period seal +
  inclusion proof inside the response. Frozen GUARDAID verdict:
  PARTIALLY SATISFIES.
- The original 20-case tally is not restated by this addendum:
  17 property cases + 3 controls; 12 SATISFIES / 1 PARTIALLY
  SATISFIES (GA-03) / 2 DOES NOT SATISFY (GA-04, GA-08) /
  2 NOT SPECIFIED (GA-15, GA-16). With the addendum: 22 cases
  (19 property + 3 controls).


> **§11.5 citation note (22 Dec 2026):** §11.5's "a single signed response format" occurs only in the evidence-on-request extension sentence. It is not tied to the claim query, does not say who signs, and does not answer Q1 (GA-19) or Q2 (GA-18). Both frozen verdicts and both model outcomes are unchanged.
