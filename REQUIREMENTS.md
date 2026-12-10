# Requirements, not a specification

What an interoperable version would have to settle. One page, written to
be argued with.

**The problem.** The party that revokes access holds no evidence of having
done so. RFC 7009 answers 200 whether or not the token existed, and says
the body is ignored. Signed revocation events in other ecosystems go to
the party being cut off. Meanwhile contracts are starting to ask the
revoker to keep evidence no specification defines.

**The smallest useful artefact.** A signed statement, returned to the
revoking party, that a revocation request for a named token was received
by a named server at a stated time, bound to that request. Receipt, not
completion. Everything below is a decision someone has to make before two
implementations can exchange one.

1. **Asking.** How does a client request it, and how does it discover
   support? An `Accept` media type works in the demo; an explicit
   parameter plus authorization-server metadata may be cleaner. Default
   behaviour must stay plain RFC 7009, byte for byte.
2. **Request binding.** RFC 7009 defines no nonce or request identifier.
   One is needed, with a name, syntax, length and uniqueness expectation,
   and a rule for a request that asks without one. Refusing before
   revoking seems right; it is still a choice.
3. **Event type.** A registered, stable event URI and a defined payload,
   if a Security Event Token is the shape. Or a different container,
   argued for.
4. **Token reference.** Never the token. A plain hash is recomputable by
   anyone holding the token and guessable if tokens are weak; a keyed hash
   needs a verification route for third parties; an opaque server-issued
   reference needs the server alive and cooperative years later. Cascade
   also belongs here: one request may kill a grant and many tokens, and
   the acknowledgement must say what it covers without enumerating secrets.
5. **Invalid and foreign tokens.** The receipt must be uniform, or the
   specification must say plainly that it is an oracle and why that is
   acceptable. RFC 7009 Sections 2.1 and 2.2 do not clearly settle another
   client's token; a profile should. Timing channels need a sentence too.
6. **Times.** Which clock, what precision, NumericDate or something
   finer, and what accuracy is claimed. `iat`, `toe` and named fields must
   have fixed relations. Above all: an execution time comes from another
   party's clock, and RFC 8417 Section 5.3 warns that time alone will not
   guarantee order. Skew allowances, monotonic counters, or sequence
   numbers may be needed before "between" means much in a dispute.
7. **Applied, if at all.** What "applied" means when there are many
   resource servers, caches and queues; who may assert it; how it is
   delivered and collected; how long the record is kept; and whether its
   availability leaking the outcome is acceptable, and to whom. This may
   belong in a separate document from receipt.
8. **Keys.** Discovery, rotation, and verification long after the key has
   retired. An acknowledgement kept for a dispute is worthless if the
   public key is gone in eighteen months. Algorithm choice and explicit
   typing, so it can never be mistaken for an access token.
9. **Who may revoke and be acknowledged.** Confidential clients are the
   easy case. Public clients, the resource owner through a dashboard, an
   agent provider acting for a user, and a bank acting on a phone call are
   the cases that motivated this and the ones RFC 7009 does not reach.
10. **Retention and privacy.** The artefact is meant to be kept and shown
    to third parties. It should carry no personal data it does not need,
    and its precise timestamps will correlate events; that trade-off is
    the revoker's to make, knowingly.
11. **Failure.** What a client does when it asked and got a plain 200
    anyway, a 503, or an acknowledgement that does not verify. Silence
    must not be readable as success.

**Out of scope, deliberately.** Proving revocation is complete everywhere,
reversing anything already executed, allocating liability, and defining
what a court or a card scheme should do with the artefact. Those are
harder problems with other owners. This one is: the revoker should not be
the only party holding nothing.
