# Run report — GUARDAID cancellation-evidence cases (implementation-neutral)

Copy this file, rename it (e.g. `run-report-guardaid-v0.3-<date>.md`), and fill it in. This template does not require adopting this package's reference model, formats, or draft-garg-oauth-revocation-acknowledgement. Map the roles onto your own system, run the cases in `cases.json` / `EXPECTATIONS.md` (GA-01…GA-17, PC-01, NC-01, NC-02) against your own implementation, and report what a verifier could and could not observe. A disagreement with a frozen expectation is as valuable as a pass — record it under Semantic objections, do not edit the expectations.

## Reporter
- System / implementation (name and version):
- Reporter:
- Date of run:
- Contact for follow-up (optional):

## Role mapping
- Principal:
- Dispenser:
- Service:
- Claim query (transport, authentication, error shape for unknown/other grants):
- Verifier (who checked exported records, from what material — published keys, seals, proofs):

## Environment and assumptions
- Clock sources and synchronisation between principal, dispenser and service:
- Period-seal key publication / discovery used by the verifier:
- Documented policy choices relied on (link or quote): stop mode; claim-query availability; export format:
- Deviations from the cases' setup that were necessary:

## Per-case results
Outcome: **pass** / **fail** / **not run** / **not applicable**. Evidence: link to, or hash of, supporting artifacts (redacted/synthetic fine).

| Case | Outcome | Deviations | Evidence / artifact references |
|---|---|---|---|
| GA-01 receipt ≠ effect | | | |
| GA-02 completed action not undone | | | |
| GA-03 held only after export | | | |
| GA-04 no proof if never received | | | |
| GA-05 inclusion verifies offline | | | |
| GA-06 tampered entry fails | | | |
| GA-07 lost response, re-query | | | |
| GA-08 query unavailable ⇒ UNKNOWN | | | |
| GA-09 swapped mandate fails | | | |
| GA-10 altered raw package fails | | | |
| GA-11 prior ticket still runs | | | |
| GA-12 no new ticket after cancel | | | |
| GA-13 unauthorized cancellation | | | |
| GA-14 refused cancellation record | | | |
| GA-15 query not an oracle | | | |
| GA-16 export minimisation | | | |
| GA-17 two seals, one period | | | |
| PC-01 positive control | | | |
| NC-01 wrong-key seal | | | |
| NC-02 recomputed closed seal | | | |

## Per-case notes
For any fail / not-applicable / deviation: what actually happened, and which frozen observation could not be made (or could be made but should not have been).

## Semantic objections
Free text: where a frozen expectation seems wrong, ambiguous, stronger than GUARDAID v0.3 claims, or weaker than it should be.

## Summary
- Cases run: _ of 20
- Headline divergences:
- May this report be quoted / linked publicly? (yes / no / ask first)
