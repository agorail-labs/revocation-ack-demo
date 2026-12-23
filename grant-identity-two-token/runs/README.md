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
