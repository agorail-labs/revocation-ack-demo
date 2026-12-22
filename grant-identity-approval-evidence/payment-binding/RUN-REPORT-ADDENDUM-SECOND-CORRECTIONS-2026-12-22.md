# RUN REPORT ADDENDUM — second corrections (currency / terms gates), 22 December 2026

Additive addendum to RUN-REPORT-CORRECTED-2026-12-22.md, which is
preserved unchanged. That report recorded two gaps found by the
independent second-pass review OUTSIDE the then-frozen cases, as
future-freeze candidates: (i) the request currency was not compared
against the terms currency; (ii) an authoritative record lacking
`current_terms` raised KeyError instead of returning INDETERMINATE.
**Both candidates are now CLOSED**, under a new freeze, by this cycle:

- Freeze: EXPECTATIONS-ADDENDUM-CURRENCY-TERMS-2026-12-22.md, commit
  4076bb14018be71ee07ff837db43a2d6076b0b31 (committed and pushed
  before any implementation change).
- Implementation: commit 2a977c881575e355e0a2493436740edee7417272
  (payment_binding.py, run_payment_tests.py only).

Semantics frozen and implemented (Part G of the addendum): two
cannot-decide gates inside `h2_r2_decision`, after the same-(iss,
grant) and authority checks and before the action/amount evaluation —
G2 (terms usability: `current_terms` absent, None, not a mapping, or
missing a field the decision reads → INDETERMINATE, never an
exception) and G1 (currency comparability: request currency missing
or different from the terms currency → INDETERMINATE, never Denied,
because the cap is denominated in the terms currency and no
conversion is defined). Matching currency leaves both previously
frozen decision directions unchanged.

## Clean-checkout verification (fresh clone, 22 Dec 2026)

Fresh clone of agorail-labs/revocation-ack-demo, branch
`grant-identity-payment-binding-corrections` at 2a977c8; Python 3.12.

| Suite | Result |
|---|---|
| Baseline grant-identity suite (`grant-identity-approval-evidence/run_tests.py`, frozen at 5184211/ba205b5) | **23/23 checks passed** (unchanged) |
| Corrected payment-binding suite (`payment-binding/run_payment_tests.py`) | **35/35 case-records passed**, exit 0 (29 previously frozen + 6 new) |
| Repository test suite (`pytest`, tests/) | **36 passed**, 0 failed, 0 skipped |

New case-records, all PASS: H2-R2-CUR-MISMATCH (USD 50 vs EUR R1
terms — the input the second-pass probe showed returning Authorized
before this freeze; now INDETERMINATE, with the exact decision_basis
asserted) · H2-R2-CUR-MISMATCH-R2 (USD vs read-only EUR R2 terms —
INDETERMINATE, not Denied; the currency gate precedes the action
check) · H2-R2-CUR-MISSING (no request currency — INDETERMINATE) ·
H2-R2-TERMS-ABSENT (no `current_terms` key — INDETERMINATE, no
exception) · H2-R2-TERMS-NULL (INDETERMINATE) · H2-R2-TERMS-UNUSABLE
(non-mapping terms — INDETERMINATE). Positive controls unchanged:
H2-R2-ALLOW (EUR/EUR) Authorized; H2-R2 main (EUR/EUR) Denied.
Original H2 and H2-eff INDETERMINATE preserved exactly.

## Independent second-pass review of this cycle

A reviewer independent of the implementer, read-only, re-read the
implementation against the frozen addendum, verified the
freeze-before-implementation commit ordering, ran both suites, and
ran its own adversarial probes. Verdict: **CLEAN WITH NOTES**. No
probe contradicted a frozen expectation; gate placement and order
(R1 → R2 → G2 → G1 → R4), the INDETERMINATE/None/decision_basis
result shape, all six frozen cases and both positive controls
conform; the cap boundary remains inclusive (EUR 1000.00 at cap
1000.00 Authorized; 1000.01 Denied).

Notes — observations OUTSIDE the frozen cases, recorded here, not
silently fixed (each would need its own freeze):

1. A present, field-complete `current_terms` whose `pay_cap` is a
   non-numeric string raises `decimal.InvalidOperation` in the
   (pre-existing) amount evaluation. The freeze defines "usable" by
   field presence; value-type validation is undefined by it. (A USD
   request against the same record is INDETERMINATE via G1 — the
   gate shields the evaluation.)
2. Currency comparison is exact and case-sensitive ("eur" →
   INDETERMINATE). The freeze defines no case normalisation; the
   failure direction is the safe cannot-decide outcome.
3. G2 accepts `dict` terms; the freeze says "mapping". A non-dict
   Mapping is treated as unusable → INDETERMINATE (safe direction).
   All synthetic inputs use plain dicts.

## Reproduction instructions

```
cd grant-identity-approval-evidence
python3 run_tests.py                 # baseline, 23 checks
cd payment-binding
python3 run_payment_tests.py         # corrected suite, 35 case-records
```
