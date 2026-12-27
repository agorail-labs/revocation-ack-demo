# Independent runs of this package

## 2026-12-23 — Fraunhofer FOKUS (Ilja Radusch)

`2026-12-23-fraunhofer-fokus-ilja-radusch.md` is Ilja Radusch's run
report, recorded verbatim with his permission (private report to the
package author, 23 December 2026; the same results were summarised by
him on the OAuth mailing list the same day). System: an OAuth 2.1 /
OpenID Connect authorization server with a delegated-agent lane, run in
CI (not production), PostgreSQL 16, package at commit 91ee21d.

**Main case: every frozen observation matched.** Both tokens active
before the parent revocation (all four introspection calls HTTP 200),
the P-token inactive and the Q-token active after it, the local grant
continued, and no event ending it was sent.

**Differences and limits, preserved as reported:**
- O1's distinguishing power is narrower than the addendum states. His
  introspection reads the token's own status and does not resolve a
  parent, so at the O1 checkpoint a simulated latest-only record also
  showed T1 active: **O1 shows both tokens were live; it does not by
  itself prove both parents were retained.** Only the post-revocation
  read distinguished the records (T1 inactive in the main case, active
  under the simulated latest-only record). The C2-at-O1 expectation is
  therefore recorded as NOT MET on this server, for the stated design
  reason. (The latest-only record itself was simulated by editing
  stored rows; the server stores one parent per token.)
- C5's setup was not reproduced: his local grants belong to one
  upstream issuer, so the third token received its own local grant. It
  stayed active, which shows the (A, P) revocation did not reach a
  same-identifier parent at another issuer, but not the package's case
  of two issuers under one local grant.
- C3, C4 and C7 do not apply: the server's dependency rule is always
  EITHER, one parent per token.
- The parent revocation was effected by an administrator command on B,
  not by processing a revocation message from A (not yet built). The
  run shows the effect of the revocation, not how B learns of it.
- A resource server that validates tokens locally and does not
  introspect accepts the revoked-parent token until it expires.

**A defect found and corrected in the run's preparation (his report,
Section "Revoking one token"):** until the tested commit, his server
also sent an event ending the local grant when a client revoked a
single token of it. They found this while preparing the run and
corrected it before the run reported here; the local grant now
continues also without a live token.

## 2026-12-24 — Fraunhofer FOKUS (Ilja Radusch): recovery groups

`2026-12-24-recovery-run-report.md` is Ilja Radusch's second report,
recorded verbatim with his permission ("You may add the report to the
package if you keep the differences and limits"; private report,
24 December 2026). System: the same authorization server as the
23 December run, this time a local run with a disposable database
(not CI, not production). Package at commit 41cdb8b. Groups run:
NA/PP/US and RC/EA/DR. Revocations were effected by an administrator
command on his server; no message from the parent issuer was received
or processed. No mutants were run on his server.

**Matched:** RC-1 and its controls; EA-1 to EA-4; PP-1, PP-2; US-1 to
US-3; DR-2; and the earlier main case, O1 and applicable controls,
with the same differences as the 23 December report (C2 at O1, C5
setup).

**Differences, preserved as reported:**
- RC-2, RC-3b and RC-3c are NOT met. After restoring a backup that
  predated the revocation, the server admitted an assertion under
  (A, P) and issued a token in each case; it cannot distinguish the
  older restored state. After an administrator ended (A, P) again, the
  assertion was refused (RC-3's outcome, reached by an administrator
  command rather than a reconciliation protocol). RC-3d was not run.
  His operator instructions now call for repeating revocations before
  startup; that is a procedure change, not a server-side fix.
- New observation: the same restore made an already-revoked token
  active again on fresh introspection, with no new assertion. The
  frozen cases at 41cdb8b observe new issuance only.
- **Chronology note (added 27 December 2026):** the two restored-token
  (T1) observations in this 24 December report — an already-revoked
  token active again on fresh introspection after the restore, in
  RC-2 and again in RC-3b/RC-3c — were made in this run, against the
  package at 41cdb8b. They predate the additive recovery-introspection
  observation group (12 model cases), whose expectations were frozen
  afterwards, on 24 December 2026, and which is published on the
  `grant-identity-two-token-experiment` branch. The implementer has
  not run that group, and does not plan a separate run of it at
  present; the 12 cases are author-run model results only, and no
  result in this index should be read as an independent run of them.
- NA-5 differs by design: the server learns a parent from the first
  valid assertion naming it (compare EA-2); there is no refusal for
  an unknown parent. NA-1, NA-2, NA-4 and DR-1 do not apply to his
  server, for the reasons stated in his report.
