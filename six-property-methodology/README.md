# Six-property cross-specification evaluation methodology (implementation-neutral)

A reusable, implementation-neutral methodology for evaluating, against six
evidence properties, any specification that deals with authorization,
cancellation/revocation, enforcement, and evidence of enforcement.

## Ownership — read first (do not misattribute)

- **The six-property framework is Thomas Madaras's** (OAuth list, 21 Dec 2026).
  It is NOT Arjun Garg's framework.
- **Spec-level analysis of the properties against GUARDAID/GNA/PRE-RCT** was
  contributed by **Chris Hopley** (OAuth list, 21 Dec 2026), and verified
  claim-by-claim in the GUARDAID package's source review.
- **The GUARDAID authors' own six-property table** is in their forthcoming
  revision (announced 21 Dec 2026); it is their table, not this package's.
- **Arjun Garg's contribution is only:** the executable operationalization of
  the properties (the guardaid-interop cases incl. GA-18/GA-19), the evidence
  mapping, the controls, and this methodology write-up.

## Contents

- `METHODOLOGY.md` — the method, classifications, and evaluator instructions.
- `TEMPLATE.md` — the common six-property evaluation template (copy per spec).
- `RUN-REPORT-TEMPLATE.md` — a clean run-report template.
- `applications.csv` / `applications.json` — machine-readable application of
  the method to the four PUBLIC specifications named below.
- `EDITOR-REFERENCE.md` — editor-ready citation/supporting reference.

## Scope rule

Applied **only to public versions**: GUARDAID draft-martinez-guardaid-00,
draft-garg-oauth-revocation-acknowledgement-04,
draft-madaras-guardsuite-gna-00, draft-madaras-preauth-receipts-00.
**No unpublished revision is evaluated.** An intentionally excluded capability
is recorded as out-of-scope / by-design, never as a defect.
