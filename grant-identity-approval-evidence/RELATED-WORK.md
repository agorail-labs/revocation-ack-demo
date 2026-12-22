# Related work — grant identity and approval evidence

Published 22 December 2026 with the grant-identity evaluation in
agorail-labs/revocation-ack-demo (branch
`grant-identity-reproduction-record`). This note is the repository-side
acknowledgement of EMILIA prior art. It corrects, by addition, the
omission of EMILIA from the evaluation's original prior-art framing;
the frozen EXPECTATIONS.md itself is not edited. It also supersedes, by
addition, one stale sentence in RUN-REPORT.md at ba205b5 — "No other
party has run this module" — which was true at author-run time and is
superseded by the external reproduction recorded in
REPRODUCTION-RECORD.md; the same sentence's second half, "no
interoperability is claimed", remains correct and stands.

The distinction this work builds on — a stable identifier is not the
version that was approved — was specified earlier for policies by the
EMILIA Protocol. In draft-schrock-ep-authorization-receipts-00 (Schrock,
9 June 2026), Section 4, an Authorization Context carries both a
`policy_id` and a `policy_hash`, and the specification requires that a
signature over a context with one policy hash MUST NOT satisfy a
requirement evaluated under a different policy hash, even for the same
policy ID. The same draft addresses what a signature does and does not
establish about what the approver saw: Section 4 requires the approver
to be shown a faithful human-readable rendering of the action, and
Section 11.3 explains why cryptography alone cannot prove the rendering
was faithful. Section 6.3 of the same draft separates historical from
current validity: offline verification establishes authenticity and
inclusion as of commit time, not current revocation status, and
implementations must not describe it as establishing that a receipt is
currently valid.

For individual operations, draft-schrock-ep-authorization-receipts-09
(3 August 2026), Section 7, defines receipt extensions in which a
lifecycle extension governing a material attempt MUST carry a non-null,
stable `operation_id`, and an extension verifier must require the
outcome artifact to bind the same operation identifier (together with
the base action and receipt digests). Iman Schrock raised the
display-provenance distinction on the OAuth list on 11 November 2026
(https://mailarchive.ietf.org/arch/msg/oauth/bkPyMtzoqpZhgI1RuttdKJ9RZNE/):
a valid signature with unestablished display provenance is a separate
result, not proof of what the person saw.

This work does not claim to have invented stable identifiers, version
or hash binding of approved terms, faithful-rendering requirements, or
operation identifiers; each is defined in the work cited above (and, for
structured authorization terms and continuing grants in other
protocols, in RFC 9396 and RFC 9635). What it adds is narrower: it
states, for a continuing OAuth grant, that a grant identifier
identifies the grant and not the terms approved at a revision; it gives
verifier semantics for approval evidence after narrowing, revocation,
and across issuers and child grants; and it provides a small synthetic
evaluation, with expectations frozen before implementation, in which
those semantics are executable and checkable.
