# Requirements for a revocation acknowledgement
Arjun Garg. Version 0.2, 11 December 2026.
Draft for discussion. Not a specification.

The Internet-Draft draft-garg-oauth-revocation-acknowledgement-00
(https://datatracker.ietf.org/doc/draft-garg-oauth-revocation-acknowledgement/)
is the current statement of these requirements. Where this file differs
from the draft, the draft governs.

## Problem
A party that asks an authorization server to revoke a token receives a
status code and nothing it can keep. Signed, timestamped revocation events
exist between providers, but they are delivered to other providers and
not to the party that revoked.

## Scope
Revocation requested by a client at an RFC 7009 endpoint. The client may
act for a resource owner and may pass the acknowledgement on. Revocation
by a resource owner directly at the server is out of scope here.

## Requirements
R1. Opt-in. A client that does not ask gets the RFC 7009 response
    unchanged. The Internet-Draft lists this as an open issue.
R2. Signed by the authorization server and verifiable offline with its
    published keys.
R3. States when the request was received and by which server.
R4. Bound to the request: names the requesting client, a client-supplied
    nonce, and a reference to the token from which the token cannot be
    recovered. The Internet-Draft lists client identification, and with
    it how the acknowledgement is bound to the client and its nonce, as
    an open issue.
R5. Claims receipt only. It does not state that the token existed,
    belonged to the client, or has stopped working.
R6. Uniform. For a given client it has the same form and, as far as
    practicable, the same timing, whether the token was valid, unknown,
    or issued to another client, so it reveals nothing that RFC 7009
    does not.
    Note: the other-client case is open. RFC 7009 Section 2.1 says such
    a request is refused; the demo follows Section 2.2 uniformity
    instead, for the reason given in docs/GOVERNING_TEXT.md item 2, and
    draft-garg-oauth-revocation-acknowledgement-00 R8 does not cover
    this case.
R7. A request for an acknowledgement that cannot be honoured fails before
    the token is revoked. The Internet-Draft lists this as an open issue
    ("Failure to issue").
R8. Retainable. It carries no expiry.
R9. Any later signal that revocation has taken effect is a separate
    artefact, because it necessarily reveals the outcome.
R10. Verifiable by a third party to whom the holder presents it.

## What it does not prove
- That the stated time is correct. It commits the issuer to a time.
- The order of events recorded on different clocks (RFC 8417, 5.3).
- That every resource server has stopped honouring the token (RFC 7009,
  2.1, on propagation delay).

## Open questions
Request signalling and discovery; token reference construction (a plain
hash is guessable for weak tokens; keyed hash versus opaque reference is
unsettled — the Internet-Draft lists this as an open issue, "Token
reference"); the error returned, and server behaviour, when an
acknowledgement cannot be issued; time precision and sequence numbers;
verification after key rotation; an acknowledgement for revocation by the
resource owner.
