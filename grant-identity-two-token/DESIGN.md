# Design — two-token multiple-parent experiment (FROZEN before implementation)

Requested by Festus Jejelowo (Gmail 1a29ff1940af701d, 22 Dec 2026) in the
form specified there and in the IETF-STRATEGIC-07 instruction. Model shape
follows Ilja Radusch's reported deployment (Gmail 1a29fe5844efb335): each
token issued at B derives from exactly one parent assertion. This is a
synthetic model of the companion draft's Sections 7–9 semantics
(draft-garg-oauth-grant-identifier-00). It is not a model of any real
deployment, and Ilja's current deployment is NOT characterised as defective
or nonconformant anywhere in this package: his latest-parent-only recording
is an explicitly documented limitation of that deployment, and the
latest-only control below is a deliberately inadequate baseline of ours,
not a description of his server.

## Model

- Issuers A and B. A assigns upstream grants P and Q. B assigns local
  grant L and records authenticated parent relationships (A, P) and
  (A, Q) for L.
- Tokens at B derive from one parent each: T1 from P, T2 from Q (issuance
  order is part of the experiment). Both target the same resource server.
- Observation = fresh introspection at B unless a case says "cached".
- L's dependency rule is part of L's revision: EITHER (L continues while
  at least one parent is live; each token follows its own parent) or
  BOTH (L ends when any parent is revoked). UNAVAILABLE means the rule
  is not available to the evaluator.
- A token is active iff: its parent grant is live, L is live under the
  dependency rule, and the token has not been individually revoked.
- When L ends, B emits exactly one event naming (B, L). No event ever
  names an upstream pair.

## Frozen expectations

Main case (EITHER; order P then Q; revoke (A, P); fresh introspection):

| Observation | Expected |
|---|---|
| T1 before revocation | Active |
| T2 before revocation | Active |
| T1 after processing P revocation | Inactive |
| T2 after processing P revocation | Active |
| L after P revocation | Continues |
| Event ending L | Absent |
| Relied-upon parent recorded for T2's post-revocation read | (A, Q) |

Controls (each states its discriminating purpose):

| # | Control | Expected | Distinguishes |
|---|---|---|---|
| C1 | Reversed issuance order (T1 from Q, T2 from P), revoke P | T1 Active, T2 Inactive, L Continues | Order-independence of correct retention |
| C2 | Latest-parent-only retention mutant | After both issuances it retains only (A, Q); on P revocation it cannot resolve (A, P), so T1 stays Active — the mutant MUST differ from the main case on T1-after | Whether the cases expose latest-only retention |
| C3 | BOTH dependency | T1 Inactive, T2 Inactive, L Ended, event ending L Present naming (B, L) | Dependency-rule sensitivity |
| C4 | UNAVAILABLE dependency rule | Authority for L cannot be established: L status UNKNOWN; no read proceeds on that basis | Missing-rule handling vs assuming either/both |
| C5 | Same identifier, different issuer: a third issuer C also has a grant named P; a token T3 under L derives from (C, P); revoke (A, P) | T3 stays Active | Pair naming vs identifier-only matching |
| C6 | Parent revision change: P revised (terms change, no revocation) | T1 stays Active; L's identity unchanged | Revision is not revocation |
| C7 | Dependency-rule change BOTH→EITHER with parents unchanged | L's identifier unchanged; L's revision increments | Rule change = new revision (companion §8) |
| C8 | Child-only revocation: a child grant of L is revoked | L Continues; T1, T2 stay Active | Subtree direction |
| C9 | Stale vs fresh: cached introspection snapshot from before the revocation | Cached view shows T1 Active; fresh view shows T1 Inactive | Observation freshness, not state |
| C10 | Historical evidence vs current authorization | T1's issuance record still exists after revocation while its current authorization is Inactive | Evidence of issuance ≠ current authority |

Preservation: the repository's existing suites (baseline grant-identity
23 checks; payment-binding 35 case-records; repository pytest) must run
unchanged on this branch.
