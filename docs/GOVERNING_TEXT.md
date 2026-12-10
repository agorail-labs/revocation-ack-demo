# Governing text

Read before coding, 10 December 2026. Short verbatim quotes; the RFCs are
the authority, this file only records what constrains the demo.

## RFC 7009, OAuth 2.0 Token Revocation

Section 2: revocation endpoint URLs "MUST be HTTPS URLs", because requests
carry plaintext credentials. The demo is in-process and has no transport;
nothing in it should be read as relaxing this.

Section 2.1, request parameters, form-encoded:

> token   REQUIRED.  The token that the client wants to get revoked.

> token_type_hint  OPTIONAL.  A hint about the type of the token submitted
> for revocation.

If the hint does not locate the token, the server "MUST extend its search
across all of its supported token types", and a server "MAY ignore this
parameter". The client includes its authentication credentials as in
RFC 6749 Section 2.3.

Section 2.1, ownership check: the server validates the client credentials
and then

> verifies whether the token was issued to the client making the
> revocation request.

> If this validation fails, the request is refused and the client is
> informed of the error by the authorization server as described below.

Section 2.1, effect and its admitted gap:

> The invalidation takes place immediately, and the token cannot be used
> again after the revocation.

> In practice, there could be a propagation delay, for example, in which
> some servers know about the invalidation while others do not.

> clients must not try to use the token after receipt of an HTTP 200
> response from the server

That propagation delay is the window this demo makes visible: a
"received" time at the authorization server and, optionally, an "applied"
time at a resource server.

Section 2.2, response:

> The authorization server responds with HTTP status code 200 if the token
> has been revoked successfully or if the client submitted an invalid
> token.

> invalid tokens do not cause an error response

> The content of the response body is ignored by the client as all
> necessary information is conveyed in the response code.

An invalid token type hint "is ignored by the authorization server and
does not influence the revocation response". Section 2.2.1 defines
`unsupported_token_type` and says that on a 503 "the client must assume
the token still exists".

### Conflicts and tensions in RFC 7009, and how the demo handles them

1. **The body.** Section 2.2 says the body "is ignored by the client". It
   does not say the server MUST NOT send one, or that the body MUST be
   empty. Read literally, it is a statement about RFC 7009 clients: they
   need nothing beyond the status code. A client that explicitly asks for
   more, with an `Accept` header RFC 7009 never mentions, is no longer
   doing plain RFC 7009; it is doing an extension. The demo therefore
   keeps the default exactly plain (200, empty body) and returns a body
   only on an explicit `Accept: application/secevent+jwt`. `Accept: */*`
   does not count as asking. An interoperable version would need a
   specification to say this, because a strict reading of Section 2.2
   could be used to argue the body must carry nothing meaningful at all.
2. **Another client's token.** Section 2.1 says a failed ownership
   validation is "refused" and the client "informed of the error";
   Section 2.2 says an invalid token gets a 200 and no error. The RFC
   does not say in so many words which rule governs a real token issued
   to someone else. Answering that case with an error, and an unknown
   token with a 200, would tell any authenticated client whether a token
   it presents exists and belongs to another client. The demo follows
   Section 2.2 uniformly: unknown, malformed, and another client's
   tokens all get the same 200, and only client-authentication failure
   and malformed requests error. This is a choice the RFC leaves open,
   and it is recorded as an open question rather than presented as
   settled. The counter-argument: an acknowledgement issued for another
   client's token attests a request the server did not act on, so a
   party holding a token it does not own can obtain signed evidence of
   a revocation request.
3. **No nonce, no request identifier.** RFC 7009 defines `token` and
   `token_type_hint` and nothing a client can use to bind a response to
   its request. The demo adds a form parameter, `ack_nonce`, required
   only when the acknowledgement is requested. That parameter is
   invented here and would need registration and a specification.
4. **"Immediately".** Section 2.1 requires immediate invalidation and
   then concedes propagation delay. An "applied" acknowledgement must
   not be read as permission to delay invalidation at the authorization
   server; in the demo the authorization server invalidates at receipt,
   and only the simulated resource server's knowledge lags.

## RFC 8417, Security Event Token (SET)

Section 1.2: an event identifier "MUST be a URI"; an event payload "MUST
be a JSON object".

Section 2: the `events` claim value "MUST be a JSON object that contains
at least one member"; each member name is a URI event identifier and each
value is the event payload object. Multiple event identifiers in one SET
"represent multiple aspects of the same state transition", not distinct
events. The demo puts exactly one event in each acknowledgement.

Section 2.2, core claims:

- `iss`: "This claim is REQUIRED."
- `iat`: "a value representing when the SET was issued. This claim is
  REQUIRED."
- `jti`: "The identifier MUST be unique within a particular event feed".
  "This claim is REQUIRED."
- `aud`: "one or more audience identifiers for the SET. This claim is
  RECOMMENDED." Optional in the RFC; required in this demo, because the
  acknowledgement is addressed to one revoking client and the verifier
  checks it.
- `sub`: "This claim is OPTIONAL", and if used "the profiling
  specification MUST define the content and format semantics". The demo
  omits `sub` and identifies the token inside the event payload by hash,
  which Section 2.2 expressly contemplates ("some SET profiles MAY choose
  to convey event subject information in the event payload").
- `exp`: "its use is NOT RECOMMENDED", since "a SET represents something
  that has already occurred and is historical in nature". The demo sets
  no `exp`: an acknowledgement the revoker keeps must not expire.
- `events`: "The 'events' claim MUST NOT be used to express multiple
  independent logical events." Event identifiers "SHOULD be stable
  values"; "the corresponding value MUST be a JSON object".
- `txn`: "An OPTIONAL string value that represents a unique transaction
  identifier", usable "to correlate these related JWTs". The demo uses
  one `txn` to tie the "received" and "applied" acknowledgements of a
  single revocation request together.
- `toe`: "the date and time at which the event occurred", a NumericDate;
  "This claim is OPTIONAL". By omitting it "the issuer indicates that
  they are not sharing an event time with the recipient" — the opposite
  of this demo's purpose, so `toe` is always present.

Section 2.3, typing: the RFC registers `application/secevent+jwt`. SETs
"MAY include this media type in the 'typ' header parameter", and it
"MUST be included if the SET could be used in an application context in
which it could be confused with other kinds of JWTs". The `typ` value
"SHOULD be 'secevent+jwt'". An OAuth authorization server issues other
JWTs, so the demo always sets `typ: secevent+jwt` and answers with
`Content-Type: application/secevent+jwt`.

Section 2.4 and Section 5.1, signing: a SET can be unsecured, but
"Unless integrity of the JWT is ensured by other means, it MUST be signed
using JWS [RFC7515] by an issuer that is trusted to do so". TLS integrity
ends with the connection; an acknowledgement kept for a later dispute
needs its own signature. RFC 8417 imposes no algorithm; the demo's
profile choice is ES256, and the verifier accepts nothing else.

Section 3: profiling specifications "MUST define how the event subject is
identified in the SET" and "MUST clearly specify the steps that a
recipient ... MUST perform to validate" it. README.md and
REQUIREMENTS.md do that for the demo, without pretending to be a
profiling specification.

Section 5.3, sequencing, is the sharpest caution in the RFC for this
design:

> Distributed systems will have some amount of clock skew. Thus, time by
> itself will not guarantee order.

> Specifications profiling SET SHOULD define a mechanism for detecting
> order or sequence of events when the order matters.

The demo's `order` command compares timestamps from one injected clock.
In a real deployment the execution time would come from a different
party's clock, and the classification would only be as good as the clock
synchronisation and the honesty of both clocks. That is an open question,
not something a signature fixes.

Section 5.2: "This specification does not define a delivery mechanism
for SETs." Returning the SET in the revocation response is a delivery
choice this demo makes; RFC 8417 neither gives nor forbids it.

Section 6, privacy: "If a SET needs to be retained for audit purposes,
the signature can be used to provide verification of its authenticity" —
the retention case this demo is built for. The same section warns that
precise `toe` values can let a recipient correlate events; here the
recipient is the revoking client itself, and the token appears only as a
hash.

### `received_at`, `iat`, and `toe`

Three times could drift apart, so the demo fixes their relations:

- `toe` is the time of the event attested: the receipt time in a
  "received" acknowledgement, the applied time in an "applied" one.
- `iat` is when the SET was issued. For "received" that is the same
  instant in this demo; for "applied" the acknowledgement can be
  collected later than the applied time, so `iat >= toe`, checked by
  the verifier.
- v0.1 also carried the named fields (`received_at`, `applied_at`) in
  the event payload, as checked duplicates of `toe`. v0.2 removed
  them: each fact now appears once, in the claims, and tools print
  `toe` under its meaningful name according to the state. All three
  values are integers (v0.2).
