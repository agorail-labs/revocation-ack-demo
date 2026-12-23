# Independent run report — two-token multiple-parent experiment

- Implementer / system: an OAuth 2.1 / OpenID Connect authorization server with a delegated-agent
  lane. Private repository; commit
  `35790f60075a53f0b81ed90d6e8f693b5243c016`.
- Date and environment: started 2026-12-23T11:41:56.438Z. CI, one server instance, PostgreSQL 16, disposable
  database, two test issuers, Node.js v26.15.1.
- Code or deployment version evaluated: the commit above. Not a production deployment. The later
  commits on the same branch, up to the one that adds these values, change only documentation.
- Package evaluated: commit `91ee21d`, with the addendum of 23 December 2026 (O1).
- Dependency rule implemented (EITHER / BOTH / none stated): EITHER. Each token has exactly one
  parent and ends with it; the local grant continues.

A and C are test issuers whose assertions the test signs. B is the server under test. P and Q are
grants of A, L is B's local grant. The resource server is a client of its own and reads every
status by a fresh introspection request, unless a row says otherwise.

## Main case (fresh introspection; issuance order P then Q; revoke (A, P))

| Observation | Expected (frozen) | Observed |
|---|---|---|
| T1 before revocation (O1) | Active | Active |
| T2 before revocation (O1) | Active | Active |
| T1 after processing P revocation | Inactive | Inactive |
| T2 after processing P revocation | Active | Active |
| L after P revocation | Continues | Continues |
| Event ending L | Absent | Absent |
| Relied-upon parent recorded for T2's read | (A, Q) | Not recorded at the read. Stored at issuance, read from all remaining token rows of the client: (A, Q) |

Additional observations, not in the package:

| Observation | Expected by us | Observed |
|---|---|---|
| T1 and T2 carry the same local grant L | Yes | Yes |
| Tokens revoked by ending (A, P) | 1 | 1 |
| `token-revoked` events for T1 | 1 | 1 |
| A new assertion under (A, P) | 400 `invalid_grant` | 400 `invalid_grant` |
| A grant that ended before it was seen: tokens revoked | 0 | 0 |
| A grant that ended before it was seen: first assertion | 400 `invalid_grant` | 400 `invalid_grant` |
| Positive control: event ending L after L itself was revoked | Present | Present |
| Positive control: T2 after L was revoked | Inactive | Inactive |

The client revokes single tokens of L at the revocation endpoint (a case of its own, T1 from P and T2
from Q; draft section 9):

| Observation | Expected by us | Observed |
|---|---|---|
| T1 after the client revoked T1 | Inactive | Inactive |
| T2 after the client revoked T1 | Active | Active |
| Event ending L after the client revoked T1 | Absent | Absent |
| Event ending L after the client revoked its last token | Absent | Absent |
| L at the next assertion | Continues | Continues |
| Positive control: event ending L after L itself was revoked | Present | Present |

The positive control shows that the check for "Absent" can fail.

## Controls run (C1–C10 as applicable)

| Control | Expected | Observed | Notes |
|---|---|---|---|
| C1 reversed order | T1 Active, T2 Inactive, L Continues | T1 Active, T2 Inactive, L Continues | |
| C2 latest-only record, O1 | T1 not Active | T1 Active (difference) | Simulated; see Differences |
| C2 latest-only record, after P revocation | T1 Active | T1 Active | Simulated; see Differences |
| C3 / C4 dependency rule | per EXPECTATIONS.md | Not applicable | Each token has one parent; there is no BOTH rule and no missing rule |
| C5 same identifier, other issuer | T3 Active | T3 Active, T1 Inactive | T3 is not under L; see the next row and Differences |
| C5 setup: T3 carries the local grant L of T1 | Yes | No (difference) | The package's setup was not reproduced; see Differences |
| C6 parent revision change | T1 Active, L unchanged | T1 Active, L Unchanged | The revision is a second assertion under P with a narrower scope |
| C7 dependency-rule change | per EXPECTATIONS.md | Not applicable | The rule is fixed |
| C8 child-only revocation | L Continues; T1, T2 Active | L Continues; T1, T2 Active | The child was written by the test; see Differences |
| C9 cached vs fresh | cached Active, fresh Inactive | cached Active, fresh Inactive | "Cached" is the earlier answer the resource server kept; the server has no answer cache for these tokens |
| C10 issuance record vs authorization | record Present, T1 Inactive | record Present, T1 Inactive | See Differences |

## Differences and their explanation

- **How P ended.** The package asks to process A's revocation of P. No message from A was received
  or processed. An administrator's command on B ended (A, P). The run shows the effect of the
  revocation, not how B learns of it.
- **Relied-upon parent.** Introspection does not record the parent it relied on. The value in the
  table was stored at issuance and read from the database by the test. The test did not select the
  row of T2 alone. It read the distinct parents of all rows that the client still had after P ended:
  T2 and one more token that was redeemed from (A, Q) afterwards. A single value in the table
  therefore stands for both rows.
- **What O1 shows here.** Introspection reads the token row and does not resolve a parent. O1
  therefore shows that both tokens were live, but it cannot detect a server that kept only the
  latest parent. The two "Active" values at O1 in the main case are no evidence that both parents
  were retained.
- **C2 at O1: expectation not met.** The addendum expects a latest-only record not to show T1 as
  Active before the revocation. T1 was Active. The cause is our design, described above: a missing
  parent does not make a token inactive here. The run therefore does not confirm that O1 tells the
  two records apart. On this server only the observation after the revocation does: T1 is Inactive
  in the main case and stays Active with the latest-only record.
- **C2 is simulated.** The server stores one parent per token. The test changed the stored rows so
  that both named only the latest parent. It did not run a server that is built that way.
- **C5: setup not reproduced.** The package places T3, from (C, P), under L. T3 did not carry L. Here
  a local grant belongs to one issuer, client and user, so T3 has a local grant of its own. "T3
  Active" shows that ending (A, P) did not reach a token whose parent has the same identifier at
  another issuer. It does not show the package's case of two issuers under one local grant, which
  this server cannot produce.
- **C8.** A token redeemed from an assertion cannot be exchanged for an onward assertion, so L
  never has a child in this product. The run records that refusal (observed: 400 `invalid_request`). The
  child record was then written by the test. Revoking it also blocks the child's client for that
  person (blocks recorded: expected 1, observed 1), which is wider than one child grant.
- **C10.** The issuance record names the client, the user and the time, not the token. The test used
  a client and user with exactly one token, so the assignment follows from the setup, not from the
  record.
- **Parent list.** The server keeps at most 100 parents per local grant and drops the least recently
  used one. Ending a parent does not use this list. It uses the parent stored with each token and a
  separate, permanent record of ended grants.
- **Assertions without a grant identifier.** Such a token has no recorded parent and cannot be ended
  this way.
- **Revoking one token.** Until this commit the server also sent an event that ends L when a client
  revoked a single token of L. We found this while preparing the run and corrected it before the
  run reported here. L now continues also without a live token, because the next assertion carries
  the same identifier. The draft does not name this case: a grant that is live but has no live token.
- **Enforcement.** A resource server that validates tokens locally and does not introspect accepts
  T1 until it expires.
