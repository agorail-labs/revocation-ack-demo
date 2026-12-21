# Grant-named verification support — implementation note

Repository: agorail-labs/revocation-ack-demo
Correction commit: 636cbbe92c37a1c8c4ba662847a921c7b37b38be
Companion draft: draft-garg-oauth-revocation-acknowledgement-04 (posted 20 December 2026, Datatracker submission 174565)

## What this note is

This note records, in non-named terms, an interoperability finding that affected this repository's reference verifier, and the correction made in this repository. It covers only facts about this repository and its own test suite. It contains no private correspondence, no external prototype source, no receipts, and no attachments.

## The limitation

The reference verifier in this repository was originally token-oriented. Its acknowledgement verifier, `verify_acknowledgement`, required the event field `token_reference` — the field a token-named revocation request produces. A grant-named request does not present a token; it presents a single-grant selector. Under the candidate grant-named model (Appendix A of the companion draft and `tests/test_candidate04.py`), the acknowledgement event for such a request carries `target_type` and `target_digest` instead: a typed, issuer-scoped digest of the selector as presented (SHA-256 over `iss|dlg_id|value`).

An independent external prototype implemented the grant-named form. Its receipts passed the underlying JWS verification against the prototype's JWKS, and their target digests matched this repository's candidate digest construction, but `verify_acknowledgement` rejected them with "missing event field 'token_reference'", because it had no grant-named form. The receipts were not malformed; the verifier did not cover the grant-named case.

## The correction (commit 636cbbe)

- A separate function, `verify_grant_acknowledgement`, was added, using the same issuer-scoped selector digest convention the external prototype implemented.
- The existing token verifier was left unchanged and remains token-specific: it still rejects grant-named receipts, as it should, because they do not carry `token_reference`.
- The representation distinction is deliberate: `target_type` and `target_digest` are kept for grant-named requests and `token_reference` is retained for token-named requests. They describe different things the requester presented.

## Interoperability result (as reported by the external implementer)

After the correction, the external implementer regenerated receipts from their unchanged prototype (the receipt key is ephemeral, so regeneration was necessary) and reran them against the corrected verifier, with no changes on the prototype side:

- `verify_grant_acknowledgement` accepted both receipts — the one for a valid subject proof and the one for an invalid subject proof.
- Changing the `dlg_id`, the nonce, the audience, or the issuer caused it to reject the valid receipt.
- The token verifier still rejected both receipts, as expected.

## Test coverage

The correction was accompanied by 37 new tests covering the grant path. The full suite at the correction commit is 92 tests, reported passing from a clean checkout by the repository author, and the external implementer also reported observing the suite passing (92) during the rerun described above.

## Limitations

- The external prototype exercised an existing revocation route on a non-shipping test branch, with proof validation and revocation operations stubbed. It demonstrates the receipt logic and the verifier correction, not a deployment.
- Response timing was not measured in the external experiment.
- This note asserts nothing about any external system beyond the interoperability result summarised above.
