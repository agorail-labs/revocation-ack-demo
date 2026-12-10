# Expected outcomes, written before implementation

10 December 2026. All scenarios use an injected clock, synthetic tokens,
and test keys. Times below are seconds on that clock.

Common setup unless a scenario says otherwise: an authorization server
with two confidential clients, `client-a` and `client-b`; a token issued
to `client-a`; a simulated resource server that learns of a revocation
30 seconds after the authorization server receives it. The authorization
server itself invalidates at receipt, as RFC 7009 Section 2.1 requires;
only the resource server's knowledge lags.

## S1. Revoke, then use the token

Revoke at t=1000 with the acknowledgement requested. Expected: 200,
`Content-Type: application/secevent+jwt`, a signed SET whose event says
state `received`, `received_at` 1000, the requesting client, the server,
the client's nonce, and a hash reference to the token — never the token.
The resource server still accepts the token at t=1010 (it has not learned
yet) and rejects it at and after t=1030. An "applied" acknowledgement
collected after t=1030 says state `applied`, `applied_at` 1030,
`received_at` 1000, same `txn`, same nonce, same token reference.

## S2. Race

Same revocation. An execution event for the same token reference at
t=1015 is classified **between received and applied**. At t=999,
**before received**; at t=1031, **after applied**. Boundary cases are
defined, not left vague: execution exactly at `received_at` counts as
between (the request had been received), and exactly at `applied_at`
counts as after applied (the resource server knew). With only the
"received" acknowledgement in hand, an execution after `received_at` is
classified **after received, applied time unknown** — the verifier must
not invent an applied time.

## S3. Replay

An acknowledgement for one token, presented as evidence about a different
token, is rejected on the token reference. The same acknowledgement
presented against a different request nonce is rejected on the nonce
binding. An acknowledgement addressed to `client-a`, verified as
`client-b`, is rejected on audience. In each case the signature is
genuine; the binding is what fails.

## S4. Tampering

Changing any claim in the payload (for example moving `received_at`
earlier) makes signature verification fail. A SET signed with a different
key than the one in the server's JWKS fails. So do a `typ` other than
`secevent+jwt` and an `alg` other than ES256, including `none`.

## S5. Invalid and foreign tokens

Three requests from `client-a`, each asking for an acknowledgement: its
own valid token, a token that does not exist, and a real token issued to
`client-b`.

Expected under option A (attest receipt only, the intended default): all
three get 200 and a signed SET of identical shape — same status, same
content type, same claim names, same event fields, state `received`. The
only differences are the ones the client itself supplied or that are
fresh per request: the token hash, the nonce it sent, `jti`, `txn`, and
the times. Nothing in the response tells the client which of the three
tokens was real, its own, or someone else's. The acknowledgement is true
in all three cases, because it claims only that a request was received.
`client-b`'s token keeps working.

Expected under option B (include an outcome): the response distinguishes
the client's own valid token from the other two. Even with the outcome
collapsed to two values, so that unknown and foreign look alike, any
authenticated client gains an oracle: present a candidate token, learn
whether it is a live token of yours. RFC 7009's uniform 200 gives away
none of that.

Known residue, to be reported rather than hidden: the optional "applied"
acknowledgement exists only where a revocation actually took effect, so
its availability is itself outcome-bearing; and response timing is not
controlled in the demo and could differ between a store hit and a miss in
a real implementation.

## S6. A client that ignores the body

No `Accept` header: plain 200, empty body, token revoked exactly as
RFC 7009 describes. `Accept: */*`: the same, because a wildcard is not a
request for a SET. A legacy client that sends no nonce and never reads
bodies works unchanged in both cases. Asking for the acknowledgement
without a nonce is the one new error: 400, and the token is not revoked,
so a client cannot half-opt-in and lose the evidence it asked for.

## Errors that stay errors

Bad client credentials: 401, no acknowledgement. Missing `token`: 400.
An invalid `token_type_hint` is ignored, per RFC 7009 Section 2.2, and
the revocation still works.
