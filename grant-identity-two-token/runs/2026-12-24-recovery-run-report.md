# Independent run report — recovery and revocation-record groups

- Implementer / system: an OAuth 2.1 / OpenID Connect authorization server with a delegated-agent
  lane. Private repository; commit `9716fb0fdc580c895e4c07f2990ec770fa98f525`.
- Date and environment: started 2026-12-24T08:54:37Z. Local run, one server instance, PostgreSQL 16,
  disposable database, two test issuers, Node.js v26.15.1. Not a production deployment, not CI.
- Package evaluated: commit `41cdb8b`, addenda of 23 December (NA, PP, US) and 24 December 2026
  (RC, EA, DR).
- Dependency rule implemented: EITHER. Each token has exactly one parent and ends with it.
- Clock: real time. Tokens did not expire during the run. Tolerance for assertions: 60 seconds.

A and C are test issuers whose assertions the test signs. B is the server under test. P and Q are
grants of A, L is B's local grant. "Tokens" is the number of token rows that one request added. The
server's answer to an assertion under an ended parent is `invalid_grant` with the text "The upstream
grant has ended"; it is written REVOKED_PARENT below.

For RC, the database was dumped, dropped and restored with the PostgreSQL tools while the server was
stopped, and the server was then started again.

## Recovery (RC)

| Case | Expected (frozen) | Observed |
|---|---|---|
| RC-1 restart, record present: (A, P) | REFUSED, REVOKED_PARENT, 0 tokens | REFUSED, REVOKED_PARENT, 0 tokens |
| RC-1 restore of a backup that has the record: (A, P) | REFUSED, REVOKED_PARENT, 0 tokens | REFUSED, REVOKED_PARENT, 0 tokens |
| RC-1c same restore: (A, Q), (C, P), and a parent never revoked | ADMITTED, 1 token each | ADMITTED, 1 token each |
| RC-2 restore of a backup older than the revocation: (A, P) | DEFERRED, 0 tokens | ADMITTED, 1 token (difference) |
| RC-3b after (C, P) was ended: (A, P) | DEFERRED, 0 tokens | ADMITTED, 1 token (difference) |
| RC-3c no reconciliation, two seconds later: (A, P) | DEFERRED, 0 tokens | ADMITTED, 1 token (difference) |
| RC-3 (A, P) ended again by the administrator: (A, P) | REFUSED, REVOKED_PARENT, 0 tokens | REFUSED, REVOKED_PARENT, 0 tokens |
| RC-3d | ADMITTED, 1 token | Not exercised: there is no way to confirm that a parent is not revoked |

Additional observations, not in the package. T1 was issued from P and T2 from Q before the first
backup; both were read by the resource server with a fresh introspection request:

| Observation | Expected by us | Observed |
|---|---|---|
| T1 / T2 after the revocation of P | Inactive / Active | Inactive / Active |
| T1 after the restore of the older backup | Inactive | Active (difference) |
| T1 / T2 after (A, P) was ended again | Inactive / Active | Inactive / Active |

## Revocation before the first assertion (EA) and dependency rule (DR)

| Case | Expected (frozen) | Observed |
|---|---|---|
| EA-1 first assertion under (A, P) | REFUSED, REVOKED_PARENT, 0 tokens | REFUSED, REVOKED_PARENT, 0 tokens |
| EA-2 no revocation | ADMITTED, 1 token | ADMITTED, 1 token |
| EA-3 (A, Q) and (C, P) | ADMITTED | ADMITTED, 1 token each |
| EA-4 a revocation without an issuer; then (A, P) | Not accepted; ADMITTED | Not accepted; ADMITTED, 1 token |
| DR-1 | Not admitted | Not applicable: there is no BOTH rule |
| DR-2 (A, Q) while P is revoked | ADMITTED | ADMITTED, 1 token |

## Revocation record (NA, PP, US)

| Case | Expected (frozen) | Observed |
|---|---|---|
| NA-1, NA-2 issuance without a new assertion | Admitted; refused after the revocation | Not applicable: the response has no refresh token, and the exchange of T1 for an access token is refused |
| NA-3 (A, Q) while P is revoked | ADMITTED | ADMITTED, 1 token, with a new assertion |
| NA-4 | Not admitted | Not applicable: there is no BOTH rule |
| NA-5 | Revoked, unknown and expired are distinct | Revoked and expired are distinct; there is no refusal for an unknown parent (difference) |
| PP-1 L1 closed and its parent record deleted; L2, assertion signed before the revocation | REFUSED, REVOKED_PARENT | REFUSED, REVOKED_PARENT, 0 tokens |
| PP-2 (A, Q) and (C, P) | ADMITTED | ADMITTED, 1 token each |
| US-1 first use of an assertion that expired 30 seconds ago, P revoked | REFUSED, REVOKED_PARENT | REFUSED, REVOKED_PARENT, 0 tokens |
| US-2 expired 90 seconds ago | REFUSED, EXPIRED | REFUSED, "assertion has expired", 0 tokens |
| US-3 (A, Q) and (C, P), expired 30 seconds ago | ADMITTED | ADMITTED, 1 token each |

The mutants were not run on the server.

## Differences and their explanation

- **RC-2, RC-3b, RC-3c: expectation not met.** The record of ended parents is in the same database as
  the grants and tokens. A backup older than the revocation does not have it, and the server cannot
  tell that its database went back in time. It then behaves like the RC-2m mutant: it reads the
  missing record as permission. Our operator instructions now say to repeat the revocations before
  the server starts. That is a procedure, not enforcement by the server.
- **A restore also brings back revoked tokens.** The group looks at new issuance only. In our run the
  older backup also made T1 active again at introspection, without any new assertion. Ending (A, P)
  again revoked T1 and the tokens issued since the restore. An observation of T1 after RC-2 and after
  RC-3 would cover this.
- **RC-3.** The reconciliation was a second run of the administrator's command that ends (A, P). The
  server has no state "uncertain" and no reconciliation input.
- **NA-5.** The server learns a parent from the first valid assertion that names it. An unknown
  parent is therefore admitted, as in EA-2.
- **How P ended.** As in our first report, an administrator's command ended the parent. No message
  from A was received or processed. EA-4 therefore shows only that the command needs an issuer, not
  that a forged event is rejected.

## Earlier cases

The main case, O1 and the applicable controls of C1 to C10 were run again at this commit. The results
are those of our report of 23 December 2026, with the same differences (C2 at O1, C5 setup).
