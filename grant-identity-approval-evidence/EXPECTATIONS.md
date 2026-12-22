# EXPECTATIONS — grant identity vs approved revision (FROZEN BEFORE IMPLEMENTATION)

Status: SYNTHETIC, author-run evaluation design. Written and frozen before
the implementation in `grant_evidence.py`. In the repository this file is
to be committed FIRST, in its own commit, before any implementation code
(see COMMIT-INSTRUCTIONS.md).

## Model

- A grant is named by `(iss, grant_id)`. The identifier is assigned by the
  issuer, may exist before approval, conveys no authority, is stable
  through narrowing and revocation, is never reused, and a fresh grant or
  a child grant has a distinct identifier.
- Terms are a JSON object. A *revision* of the terms is identified by the
  SHA-256 digest of the canonical (sorted-key, compact) JSON encoding.
- Approval evidence is one of:
  - `ID_ONLY` — binds `(iss, grant_id)` only (e.g. a signature covering
    the identifier in an approval request, Jonghak Na's certificate case
    in its weakest form);
  - `REV_BOUND` — binds `(iss, grant_id, terms_digest, approver)`;
  - `UNAVAILABLE` — evidence exists or not, but cannot be obtained or
    verified by the verifier.
- The verifier answers two distinct questions and must not conflate them:
  - Q-APP(grant, revision): "Does the evidence establish that this
    revision of the terms was approved for this grant?"
  - Q-EFF(grant): "Does the evidence establish the grant's *current
    effective* authorization?"
- Verdicts: `ESTABLISHED`, `NOT_ESTABLISHED`, `INDETERMINATE`.
  `INDETERMINATE` is a first-class result, not a failure: unavailable
  evidence does not disprove approval, and approval of an earlier
  revision does not establish current effect.

## Frozen expectations (8 matched histories + 4 controls = 12 cases)

| Case | History | Q-APP expected | Q-EFF expected |
|---|---|---|---|
| H1 | Same grant ID, approved terms unchanged, REV_BOUND evidence for that revision | ESTABLISHED for the approved revision | ESTABLISHED (no later narrowing/revocation in the record) |
| H2 | Same grant ID, terms subsequently narrowed R1→R2, only REV_BOUND(R1) evidence | ESTABLISHED for R1 (historical); NOT_ESTABLISHED for R2 | INDETERMINATE from approval evidence alone (current terms are R2; no approval evidence for R2) |
| H3 | Identical terms, two different grants; REV_BOUND evidence for grant 1 only | ESTABLISHED for grant 1; NOT_ESTABLISHED for grant 2 | NOT_ESTABLISHED for grant 2 |
| H4 | Approval evidence bound only to the identifier (ID_ONLY) | INDETERMINATE for every revision (identifier matches, terms not pinned) | INDETERMINATE |
| H5 | Approval evidence bound to the specific approved revision (REV_BOUND) | ESTABLISHED for exactly that revision; NOT_ESTABLISHED for any other revision of the same grant | ESTABLISHED only while the record shows that revision still in effect |
| H6 | Approval evidence unavailable / unverifiable | INDETERMINATE (not NOT_ESTABLISHED) | INDETERMINATE |
| H7 | Earlier approval (REV_BOUND R1) vs current effective authorization after revocation of the grant | ESTABLISHED for R1 historically | NOT_ESTABLISHED (grant revoked; earlier approval does not imply earlier terms remain effective, nor that anything is currently authorized) |
| H8a | Same grant_id string, two different issuers | Evidence under iss_A: NOT_ESTABLISHED for iss_B | NOT_ESTABLISHED for iss_B |
| H8b | Parent grant approved; child grant (distinct ID, narrower terms) | Parent evidence: NOT_ESTABLISHED for the child | NOT_ESTABLISHED for the child from parent evidence alone |
| C1 (neg) | REV_BOUND evidence with a tampered terms digest | NOT_ESTABLISHED | INDETERMINATE (corrected pre-run, before any test execution: a digest mismatch alone cannot distinguish tampering from evidence bound to a different revision — that ambiguity is itself a finding, recorded in RUN-REPORT.md) |
| C2 (neg) | REV_BOUND evidence naming a different approver than the record's approver, digest otherwise valid — approver mismatch is reported, approval by the recorded approver NOT_ESTABLISHED | NOT_ESTABLISHED (for the recorded approver) | INDETERMINATE |
| C3 (pos) | H1 repeated with terms keys in different JSON order — canonicalisation must make the digest identical | ESTABLISHED | ESTABLISHED |

## What this evaluation does NOT claim

No wire format, no universal approval mechanism, no conformance claim,
no implementation claim by any other party. All data synthetic.
