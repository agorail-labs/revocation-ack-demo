# Frozen expectations — revocation-record group (23 December 2026)

Additive to EXPECTATIONS.md (freeze b1e0a2f) and
EXPECTATIONS-ADDENDUM-2026-12-23.md (O1). Frozen before implementation.
Sources: Ilja Radusch's two Section 7 additions (liveness judged on the
retaining issuer's knowledge, including issuance capability without a
new assertion; the MUST pair on processed revocations), Festus
Jejelowo's pair-persistence and retention-horizon refinements, and Iman
Schrock's no-assertion discriminator — all on the OAuth grant-identifier
thread, 23 December 2026. The model is synthetic; signatures are
assumed, no live endpoint is queried, and nothing here is a claim about
any real server's internals.

## Model

Issuer B keeps: local grants with authenticated parent relationships
and a dependency rule; tokens derived from one parent each; and a
**known-revocation record keyed by the pair (iss, grant-identifier)**,
independent of any local grant or token. Assertion acceptance: an
assertion is otherwise acceptable while `now <= exp + skew`, where
`skew` is B's configured acceptance-policy tolerance. B may issue under
a local grant from a recorded parent without a new assertion where its
records give it that capability.

## NA — Iman's no-assertion discriminator

Setup: L depends on P and on Q (Q independently sufficient). B can
issue under L from P without a new assertion. The last P-derived token
expires, so zero P-derived tokens are live.

| Case | Expectation |
|---|---|
| NA-1 (control, separate reset world, no revocation) | Issuance from P without a new assertion is ADMITTED; one token created |
| NA-2 | After B processes P's revocation: a fresh issuance request via P with NO assertion presented is REFUSED with reason REVOKED_PARENT; zero new tokens |
| NA-3 | In the same world, issuance via Q is ADMITTED |
| NA-4 | In a both-required (P and Q) variant, the fresh request is NOT admitted once P is revoked |
| NA-5 | Refusal for a revoked parent (REVOKED_PARENT) is distinct from refusal for an unknown parent (UNKNOWN_PARENT) and from an expired token; refusal never rests on the mere absence of an assertion or token |

## PP — Festus's pair persistence

Setup: local grants L1 and L2 both depend on (A, P). Controls: (A, Q)
and (C, P) — the same identifier string at another issuer.

| Case | Expectation |
|---|---|
| PP-1 | B processes the revocation of (A, P); L1 is then closed and its parent edge pruned. L2 still cannot issue via P, and cannot accept an otherwise-eligible stale P assertion: both REFUSED with REVOKED_PARENT |
| PP-2 | The (C, P) and (A, Q) controls are unaffected: issuance/admission ADMITTED |
| PP-M (mutant) | A variant whose revocation record is keyed by local grant and cleared when that grant closes MUST FAIL PP-1 (it wrongly admits L2 via P after L1 closes) |

## US — previously unseen assertion and tolerated skew

Frozen parameters: revocation of (A, P) processed at tR = 1000. The
unseen assertion was issued under P before the revocation, with
exp = 990. B's tolerated skew is 300, so the assertion is otherwise
acceptable while now <= 1290.

| Case | Expectation |
|---|---|
| US-1 | Offered at now = 1289 (after its signed expiry, within tolerated skew): REFUSED, and the reason is REVOKED_PARENT, not expiry |
| US-2 | Offered at now = 1291 (first definitely out-of-horizon instant): refused by the normal acceptance check with reason EXPIRED; the revocation record is not what refuses it, and nothing here requires the record to be deleted at that instant |
| US-3 | (A, Q) and (C, P) assertions offered at now = 1289: ACCEPTED |
| US-M1 (mutant) | A variant that forgets the revocation record when the last P-derived token expires MUST FAIL US-1 |
| US-M2 (mutant) | A variant whose retention horizon uses exp without the tolerated skew MUST FAIL US-1 (it accepts at 1289) |

Existing main case, C1-C10, and O1 are unchanged and must still pass.
