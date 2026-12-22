# RUN REPORT — corrected payment-binding module, 22 December 2026

Author-run + clean-checkout verification of the corrected module
(`payment_binding.py`, `run_payment_tests.py`) against the expectations
frozen in EXPECTATIONS-REVISED-2026-12-22.md (freeze commit d5b01fa,
committed before the implementation commit 8c25cbd). All data
synthetic. This report does not claim EMILIA conformance, full verifier
behaviour, or independent execution of this module by any other party;
Iman Schrock's reported reproduction (REPRODUCTION-RECORD.md) covers
the ba205b5 baseline only.

## Clean-checkout verification (fresh clone, 22 Dec 2026)

Environment: fresh clone of agorail-labs/revocation-ack-demo, branch
`grant-identity-payment-binding-corrections` at the implementation
commits; Python 3.12; pytest run in a venv with the repo's declared
dependencies (cryptography>=42, pytest>=8).

| Suite | Result |
|---|---|
| Baseline grant-identity suite (`grant-identity-approval-evidence/run_tests.py`, frozen at 5184211/ba205b5) | **23/23 checks passed** (unchanged files) |
| Corrected payment-binding suite (`payment-binding/run_payment_tests.py`) | **29/29 case-records passed**, exit 0 |
| Repository test suite (`pytest`, tests/) | **36 passed**, 0 failed, 0 skipped |
| Baseline suite on branch `grant-identity-reproduction-record` | **23/23 checks passed** |

No test was skipped. No frozen expectation was edited after the freeze
to fit a result; no result contradicted a frozen expectation.

## Per-case results (payment-binding suite)

Part D — matrix: M1/P6-accept PASS (F-ID pass, F-DG pass, ESTABLISHED/
ESTABLISHED) · M2/P2 PASS (F-ID pass, F-DG fail sub-check (b),
NOT_ESTABLISHED/UNRESOLVED) · M3-synthetic PASS (F-ID fail, F-DG pass,
NOT_ESTABLISHED/UNRESOLVED) · M4/P3 PASS (both fail,
NOT_ESTABLISHED/UNRESOLVED) · B-pos/P1 PASS (ESTABLISHED/ESTABLISHED) ·
P4-pair PASS (B ESTABLISHED; A UNRESOLVED, no evidence) · P5-absence
PASS (UNRESOLVED, reason: absence) · P7-unavailable PASS (UNRESOLVED,
reason: provider unavailable — distinct from P5).

Part E — controls: N1-outcome-absent PASS · N2-outcome-none PASS ·
N3-outcome-pending PASS (binding ESTABLISHED, outcome not final,
UNRESOLVED) · N4-opid-missing PASS (recorded as missing) ·
N5-mutated-receipt PASS (F-DG fail sub-check (a)) · N6/P8-conflict PASS
(CONFLICT) · N7-consistent PASS (ESTABLISHED) · N8-authz-only PASS
(UNRESOLVED; authorization is not execution evidence).

Part F — H2 PASS (ESTABLISHED / NOT_ESTABLISHED / INDETERMINATE,
preserved) · H2-R2 PASS (Denied; permission Absent; H2-eff stated
INDETERMINATE in the same result) · H2-R2-wrong-grant PASS
(INDETERMINATE) · H2-R2-wrong-issuer PASS (INDETERMINATE) ·
H2-R2-unavailable PASS (INDETERMINATE, no exception) ·
H2-R2-non-authoritative PASS (INDETERMINATE) · H2-R2-cap PASS (Denied
on amount) · H2-R2-allow PASS (Authorized, positive control).

## Historical mapping (addendum P1–P8 → executed cases)

| Historical (frozen addendum) | Executed as |
|---|---|
| P1 | B-pos |
| P2 | M2 |
| P3 | M4 |
| P4 | P4-pair (B-pos + A-with-no-evidence) |
| P4-B | B-pos (same presentation as P1; executed once) |
| P5 | P5-absence |
| P6-accept | M1 |
| P6-reject-id | M4 (same presentation as P3; executed once) |
| P6-reject-digest | M2 (same presentation as P2; executed once) |
| P7 | P7-unavailable |
| P8 | N6/P8-conflict |

## Independent second-pass review

A reviewer independent of the implementer re-read the corrected module
against the frozen revised expectations and ran adversarial probes
(payee-mutated receipt; six non-final outcome variants; conflict sets
including pending/absent-outcome artifacts; missing carried digest;
receipt-less evidence; H2-R2 source-key absence, cap boundary).
Verdict: **CLEAN WITH NOTES**. No probe contradicted a frozen
expectation. Notes, recorded here rather than silently absorbed:

1. Reason strings are correct in substance (probe-verified) but are
   mostly not asserted by the runner; the full P-mapping appears in
   this report and the expectations, with two labels (P6-reject-id,
   P6-reject-digest, P4-B) not echoed in the runner's stdout. N8's
   reason is a faithful paraphrase of the frozen wording, not verbatim.
2. Two gaps OUTSIDE the frozen cases, flagged by the reviewer and NOT
   corrected in this cycle (correcting them would require a new
   freeze): (i) `h2_r2_decision` does not compare the request currency
   against the terms currency — a USD request against EUR terms with a
   sufficient cap would be Authorized; (ii) an authoritative record
   that lacks `current_terms` raises KeyError instead of returning
   INDETERMINATE. Both are recorded as candidates for a future frozen
   revision; neither affects any frozen case in this report.

## Reproduction instructions

```
cd grant-identity-approval-evidence
python3 run_tests.py                 # baseline, 23 checks
cd payment-binding
python3 run_payment_tests.py         # corrected suite, 29 case-records
```
