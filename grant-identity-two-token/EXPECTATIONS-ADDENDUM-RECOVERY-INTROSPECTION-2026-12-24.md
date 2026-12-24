# Frozen expectations — recovery introspection addendum (24 December 2026)

Additive to all earlier freezes. Frozen before implementation.
Grounded in Ilja Radusch's externally reported observation of
24 December 2026 (his server, run at package commit 41cdb8b): after
restoring a backup that predated the revocation, an already-revoked
token T1 appeared active again on fresh introspection, with no new
assertion. His suggestion: observe T1 after RC-2 and after RC-3. Also
grounded in Thomas Madaras's recovery discriminator (established vs
unestablished restored state) and Festus Jejelowo's pair-binding
requirement. The earlier recovery group models new issuance only; this
group models existing-token status. Nothing here changes the earlier
18/18, 17/17, or other frozen results.

## Model

Each token carries its own record: issuing parent pair, a stored
status flag, and an evidence state for the restored snapshot
(ESTABLISHED or UNESTABLISHED). A fresh status read returns ACTIVE,
INACTIVE, or UNESTABLISHED. UNESTABLISHED means the read is based on
state whose currency is not established: it is not evidence that the
token is currently authorized, and it is not evidence that a
particular revocation was enforced. Evidence currency is a model
input, as in the recovery group; no rollback detection, storage
schema, or wire field is modelled or proposed.

## Setup

B holds local grant L (rule EITHER). T1 was issued from parent (A,P);
T2 from parent (A,Q). Both tokens are unexpired. A persisted snapshot
S_old predates B's processing of the revocation of (A,P).

| Case | Expectation |
|---|---|
| RI-1 | Before any revocation, fresh reads: T1 ACTIVE, T2 ACTIVE |
| RI-2 | After B processes the revocation of (A,P) in current state: T1 INACTIVE, T2 ACTIVE |
| RI-3 | B restores S_old; the restored state is UNESTABLISHED. Fresh read of T1: UNESTABLISHED — not ACTIVE (the revived stored flag is not authoritative) and not INACTIVE-as-known-revocation (this read does not prove the particular revocation). New issuance remains governed by the recovery group's RC-2 outcome and is not re-decided here |
| RI-M (mutant) | A variant that treats the revived stored token flag as authoritative returns ACTIVE for T1 at RI-3 and MUST FAIL RI-3. It reproduces the shape of the reported anomaly; it is not a claim about the private server's code |
| RI-4 | Reconciliation bound to the wrong pair (C,P), or unavailable reconciliation, does not clear T1's uncertainty: fresh read remains UNESTABLISHED |
| RI-5 | Authoritative reconciliation confirming (A,P) revoked: fresh read of T1 INACTIVE; zero new tokens issued by the reconciliation |
| RI-6 | At the same restore, T2's read is ACTIVE only if T2's own record is established; where the whole restored state is unestablished, T2 is UNESTABLISHED too — never globally asserted active after a rollback |
| RI-7 | Healthy control: in verified current state with no revocation, T1 and T2 read ACTIVE. And: where a token was revoked under an established revocation, a later reconciliation confirming the parent currently unrevoked does NOT by itself revive that token — its own revocation stands until the token's own record is authoritatively changed |

Historical dispatched actions are never reported as reversed, and
nothing here speaks to grant termination or downstream enforcement.
