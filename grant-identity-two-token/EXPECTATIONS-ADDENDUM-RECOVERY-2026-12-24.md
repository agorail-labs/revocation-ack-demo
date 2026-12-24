# Frozen expectations — recovery and early-revocation group (24 December 2026)

Additive to the frozen expectations at b1e0a2f, the O1 addendum, and the
revocation-record addendum (freeze 43b9f9f). Frozen before
implementation. Sources: Thomas Madaras's recovery and
pre-first-assertion cases and his three observation points, and Festus
Jejelowo's recovered-vs-uncertain discriminator, on the OAuth
grant-identifier thread, 24 December 2026 (Gmail 1a2a5d6a5b9373c8,
1a2a5f6f34dbe7b9, 1a2a606489e83c37). Synthetic model: persisted state is
simulated by explicit snapshots; reconciliation is a declared trusted
authority input bound to an (iss, grant-identifier) pair; no storage
mechanism, database behaviour, or trusted local time is modelled or
claimed.

## Model additions

A snapshot captures the pair-keyed revocation record and the token
counter. Restoring a snapshot yields a recovery state for each recorded
or previously known parent: VERIFIED_CURRENT (the restored record is
established as current and applicable) or UNCERTAIN (currency or
integrity not established). Admission decisions record (decision,
reason, tokens minted by this check, relied-on pair). Reasons add
DEFERRED_UNCERTAIN to the existing set. Reconciliation is an
authoritative input naming exactly one pair; it can confirm a
revocation for that pair, or confirm the pair's current unrevoked
state; a failed or unavailable reconciliation changes nothing, and the
passage of time alone never resolves uncertainty.

## RC — recovery (Thomas's three observations)

Setup: B has local grant L with parents (A,P), (A,Q), (C,P); B
processes the authenticated revocation of (A,P); a snapshot is taken.

| Case | Expectation |
|---|---|
| RC-1 | Restart from a snapshot whose revocation record is VERIFIED_CURRENT: an otherwise-acceptable (A,P) assertion offered within its horizon is REFUSED with reason REVOKED_PARENT, relied-on pair (A,P); zero tokens minted |
| RC-1c | Healthy-recovery control: with no revocation processed, restart from a verified snapshot and the same assertion ADMITTED, exactly one token minted; (A,Q) and (C,P) controls in RC-1 also ADMITTED |
| RC-2 | Restore an earlier snapshot taken BEFORE the revocation, or one whose currency is UNCERTAIN: issuance via (A,P) is DEFERRED with reason DEFERRED_UNCERTAIN (not REVOKED_PARENT, not ADMITTED); zero tokens minted; the record states basis=uncertain-restored-state, and no enforcement of the particular revocation is claimed |
| RC-2m (mutant) | A variant that silently treats the restored absence of the record as permission (admits via (A,P)) MUST FAIL RC-2 |
| RC-3 | The same uncertain B, after authoritative reconciliation confirms the revocation of (A,P): the same assertion is REFUSED with reason REVOKED_PARENT (basis=reconciliation), zero tokens minted |
| RC-3b | Binding control: reconciliation naming (C,P) or (A,Q) does NOT resolve (A,P)'s uncertainty; (A,P) issuance remains DEFERRED |
| RC-3c | Unavailable reconciliation leaves the state DEFERRED; elapsed time alone never flips it to ADMITTED |
| RC-3d | Complementary control: reconciliation confirming (A,P) currently unrevoked, with all other checks passing, ADMITTED with exactly one token minted |

## EA — revocation before the first assertion

Setup: B has NO local grant, parent relationship, or token mentioning
(A,P) when the authenticated revocation of (A,P) is processed. The
record is pair-keyed and persists independently of any local grant.

| Case | Expectation |
|---|---|
| EA-1 | B later creates L referencing (A,P) and (A,Q). The first-ever assertion under (A,P), otherwise eligible and within horizon, is REFUSED with reason REVOKED_PARENT on the basis of the pre-relationship record; zero tokens minted. This is a record-based refusal, distinct from UNKNOWN_PARENT |
| EA-2 | Matched control without the prior revocation: the first assertion under (A,P) is ADMITTED, exactly one token minted |
| EA-3 | (A,Q) and (C,P) first assertions in the EA-1 world are ADMITTED |
| EA-4 | An unauthenticated or unbound event (wrong issuer, or no pair binding) is NOT accepted as a known revocation: a later first assertion under the real (A,P) is judged on its own checks (ADMITTED in the control world) |
| EA-M (mutant) | A variant that discards a revocation event when no matching local grant or edge exists MUST FAIL EA-1 (it admits) |

## Dependency-rule note (limitation carried forward, exercised here)

The earlier module's issue_without_assertion does not consult the
dependency rule (its NA-4 passed by attempting issuance via the revoked
parent itself). This group evaluates the rule at admission: in a
BOTH-required grant, an attempted issuance via Q while P is revoked is
NOT admitted; in the EITHER grant with Q independently sufficient, it
is ADMITTED. The earlier frozen outputs are unchanged; this is an
additive correction of coverage, recorded as a limitation of the
earlier group's NA-4 construction.

| Case | Expectation |
|---|---|
| DR-1 | BOTH-required, P revoked: issuance via Q NOT admitted (reason PARENT_SET_INCOMPLETE), zero tokens |
| DR-2 | EITHER, Q independently sufficient, P revoked: issuance via Q ADMITTED |

Existing main case, C1-C10, O1, and the NA/PP/US group are unchanged
and must still pass.
