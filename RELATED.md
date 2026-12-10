# Related work

Two individual Internet-Drafts touch this ground. Both were read on
10 December 2026. Neither is a working-group document, and this demo is
not a competitor to either: it makes a weaker claim, delivers it to the
revoker, and binds it to the request.

**draft-parecki-oauth-global-token-revocation, Section 5.** Aaron
Parecki's draft (-06, February 2026, expired 29 August 2026) lets an
external identity provider or security incident tool ask an authorization
server to revoke all of a user's tokens and require re-authentication; its
204 means revocation has begun, not that it has finished. Section 5 closes
that gap in the direction this demo also cares about — back to the caller:
the authorization server MAY transmit a CAEP "Session Revoked" event to a
preconfigured Shared Signals stream for the caller, once all tokens for
the subject have been revoked and the re-authentication requirement
enforced. It is entirely optional, defines no metadata parameter to
discover it, and binds the event to the subject rather than to the
specific request. It attests completion, to an identity provider or
security tool, over infrastructure the two parties set up in advance. This
demo differs in each respect: the claim is receipt rather than completion,
the recipient is the revoking user or client rather than an enterprise
caller, the artefact comes back in the revocation response itself with no
stream to preconfigure, and a client nonce binds it to one request. The
completion event is the stronger and more useful signal where the
infrastructure exists; it is also the one that cannot be uniform across
valid and invalid tokens, which is why this demo starts smaller.

**draft-watts-oauth-agent-revocation-closure, and its sink-attested
companion.** D. O. Watts's draft (-04, 16 November 2026, Informational)
asks the harder question: after invalidation begins, when may a deployment
claim that revoked authority can no longer cause a new consequential
operation within a declared scope? It defines authority epochs, delegation
lineage, admission fencing and closure states, and Section 11 defines
Closure Receipt semantics while leaving the wire encoding to a future
profile — a signed JWT, COSE object or SCITT statement. A receipt asserting
CLOSED should carry the epoch, the declared scope, the status, request and
closure times or monotonic sequence information, a barrier digest or
identifier, an evidence digest or reference, any unresolved paths, and
the authorised issuer; unknown state
produces UNKNOWN or PARTIAL, never CLOSED. Delivery to the revoking party
is not specified. The companion draft-watts-sink-attested-closure
(experimental) adds per-sink COSE-signed epoch acknowledgements, so each
enforcement point attests for itself. That is a far stronger claim than
anything here, and the right shape for agent delegation across domains,
where a token is only one of several ways authority survives. This demo
sits underneath it: one token, one server, receipt and local application,
encoded and running today, addressed to the revoker and bound to its
request. If closure receipts are ever profiled, a receipt-of-request
artefact is the first input they will need, and the invalid-token
uniformity problem in README.md will be waiting for them too.
