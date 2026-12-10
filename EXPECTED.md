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

---

# v0.2 expected outcomes, written before the v0.2 code

10 December 2026. Three changes and one new scenario. Everything not
mentioned here keeps its v0.1 expected outcome above.

## (a) Redundant fields removed

In v0.1 the event payload duplicates the claims: `received_at` equals
`toe`, `received_by` equals `iss`, `requested_by` equals `aud`, and the
applied acknowledgement carries both `received_at` and `applied_at`. In
v0.2 each fact appears once, in the SET claims: `iss` is the server that
received the request, `aud` is the revoking client (see (b)), `toe` is
the time of the attested event — the receipt time for state `received`,
the applied time for state `applied` — and `iat`, `jti`, `txn` are as
before. The event payload keeps only `state`, `token_reference` and
`nonce` (plus `outcome` under option B). Expected: no acknowledgement
contains `received_at`, `received_by`, `requested_by` or `applied_at`
anywhere; the verifier rejects an acknowledgement that carries any of
them in the event payload; the applied acknowledgement no longer states
the receipt time, so the receipt time used in ordering comes from the
received acknowledgement and the two are paired by `txn` and token
reference. The verifier and the order command still print the times
under their meaningful names, taken from `toe` according to state.
S1's field assertions change accordingly; its behaviour does not.

## (b) Audience semantics

`aud` names the revoking client: the party the acknowledgement was
issued to, its original recipient — not whoever later presents it.
Expected: verification takes the expected revoking client as an input
independent of the presenter; a third party verifying a relayed
acknowledgement checks the signature and that `aud` is the revoking
client it expects, and presenter identity is out of band, not a claim.
Nothing in the artefact names or authenticates a presenter.

## (c) Integer times

All NumericDate values are integers: `iat` and `toe` in every
acknowledgement, the injected clock, and execution times given to the
order command. Expected: the issuer never emits a float time; the
verifier rejects a non-integer `iat` or `toe` even when the signature is
valid; the order command rejects a non-integer execution time. The S2
boundary at 1029.999 disappears — the last whole second before applied
is 1029 — and the other boundaries are unchanged: exactly at the
receipt time is between, exactly at the applied time is after applied,
and with no applied acknowledgement the wording stays "after received,
applied time unknown".

## S7. Two-hop relay

The revoking client passes its acknowledgements on to a second party —
the resource owner it acted for, or a dispute handler — who verifies
them with the authorization server's published keys. No new transport:
the artefact is simply handed over, as in the demo's in-process model.

- S7a. The relayed received acknowledgement verifies for the second
  party when the expected audience is the original revoking client,
  even though the presenter is not that client.
- S7b. A relay that alters any byte of the SET fails verification at
  the second hop.
- S7c. The second party can order an execution from the two relayed
  acknowledgements: t=1015 is between received and applied, with the
  S2 boundaries unchanged.
- S7d. A relayed acknowledgement checked against a different expected
  revoking client is rejected on audience. Being handed the artefact
  does not make the holder its audience.
