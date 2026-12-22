# Grant-named verification — named implementation-experience record

Repository: agorail-labs/revocation-ack-demo
Correction commit: 636cbbe92c37a1c8c4ba662847a921c7b37b38be
Companion draft: draft-garg-oauth-revocation-acknowledgement-04 (posted 20 December 2026, Datatracker submission 174565)
Supersedes: the non-named version of this note at commit 5f27477734ce85c7cc79d8afdefcedd60cf4d12a. This named version is published with the implementer's explicit consent to named repository publication (21 December 2026; see chronology). It contains no prototype source, no receipts, and nothing from private correspondence beyond the approved wording and the reported results.

## Approved implementation-experience wording (Ilja Radusch, edited by him, 21 December 2026 — verbatim)

Ilja Radusch (Fraunhofer FOKUS) independently prototyped the grant-named revocation acknowledgement mechanism proposed in revision -04 of this document, adapting the Appendix A claim set and the accompanying reference implementation's issuer-scoped selector digest.

Every signed claim in the prototype's acknowledgement is fixed before the subject proof is evaluated, so the server signs the acknowledgement first and then checks the proof. Receipts for valid and invalid proofs therefore had the same structure and response length by construction, differing only in per-request values (jti, txn, iat, toe). Failed client authentication produced an error and no receipt. A failure to sign was reported as a server error before any revocation took place. A selector that may name more than one grant received the uniform response without a receipt, and a public client received a receipt with its uniform response.

The experiment also identified an interoperability gap in the original token-oriented reference verifier, motivating the addition of explicit grant-named verification support. Receipts regenerated from the unchanged prototype then verified with the grant-named verifier, for both valid and invalid proofs, without changes on the prototype side.

The prototype exercised an existing revocation route on a non-shipping test branch, with proof validation and revocation operations stubbed. Response timing was not measured. A valid request ends the grant before the response and a failed proof does not, so the timing difference exists with or without a receipt; a receipt neither adds nor removes it.

## Chronology

- 20 Dec 2026, 03:52 UTC — draft-garg-oauth-revocation-acknowledgement-04 posted (Datatracker submission 174565).
- 20 Dec 2026, 05:04 UTC — Arjun Garg invited Ilja Radusch to prototype the grant-named receipt comparison (valid vs invalid subject proof, authenticated client).
- 20 Dec 2026, 13:09:42 UTC — Ilja reported the prototype and its results, and reported the verifier gap in his own words: "verify_acknowledgement rejects both with "missing event field 'token_reference'". It has no grant-named form yet: §6 binds the selector, not a token."
- 20 Dec 2026, 13:27:18 UTC — Ilja offered to contribute to describing the prototype and to rerun later.
- 20 Dec 2026 — Arjun reported reproducing the error, adding a separate `verify_grant_acknowledgement` using Ilja's digest convention (token verifier unchanged, token-specific), 92 tests passing from a clean checkout including 37 new grant-path tests, at commit 636cbbe92c37a1c8c4ba662847a921c7b37b38be in agorail-labs/revocation-ack-demo.
- 20 Dec 2026, 14:34 UTC — Arjun shared proposed attribution wording for the draft and the list.
- 21 Dec 2026, 15:43:51 UTC — Ilja confirmed the rerun against 636cbbe: `verify_grant_acknowledgement` accepts both receipts (valid and invalid proof), no changes on the prototype side, receipts regenerated from the unchanged prototype commit because the receipt key is ephemeral; tampering with `dlg_id`, nonce, audience or issuer makes it reject the valid receipt; "your suite passes (92)"; the token verifier still rejects both, as it should. He approved attribution for the draft and the list and supplied the edited wording above.
- 21 Dec 2026, 19:02:33 UTC — Ilja explicitly approved named publication of this record (approved wording + chronology) in this repository.

## The limitation (original reference verifier)

The reference verifier was originally token-oriented. Its acknowledgement verifier, `verify_acknowledgement`, required the event field `token_reference`. A grant-named request presents a single-grant selector, not a token; under Appendix A its acknowledgement event carries `target_type` and `target_digest` instead: a typed, issuer-scoped digest of the selector as presented (SHA-256 over `iss|dlg_id|value`). The prototype's receipts passed the underlying JWS verification against the prototype's JWKS, and their target digests matched this repository's candidate digest construction, but `verify_acknowledgement` rejected them because it had no grant-named form. The receipts were not malformed; the verifier did not cover the grant-named case.

## The correction (commit 636cbbe)

- A separate function, `verify_grant_acknowledgement`, was added, using the same issuer-scoped selector digest convention the prototype implemented.
- The existing token verifier was left unchanged and remains token-specific: it still rejects grant-named receipts, as it should, because they do not carry `token_reference`.
- The representation distinction is deliberate: `target_type` and `target_digest` are kept for grant-named requests and `token_reference` is retained for token-named requests.

## Interoperability result (as reported by Ilja Radusch)

After the correction, Ilja regenerated receipts from his unchanged prototype (the receipt key is ephemeral, so regeneration was necessary) and reran them against the corrected verifier, with no changes on the prototype side, and **without any prototype-side changes for the correction itself**:

- `verify_grant_acknowledgement` accepted both receipts — valid and invalid proof.
- Changing the `dlg_id`, the nonce, the audience, or the issuer caused it to reject the valid receipt (tamper controls).
- The token verifier still rejected both receipts, as expected.
- The repository suite passed (92), as reported by Arjun and as observed by Ilja during his rerun.

Additional results Ilja reported on 20 Dec 2026: three further proof failures behaved like the invalid-proof case (a proof that is not a token, a proof issued to another client, and the agent's own delegated token offered as proof); `Accept: */*` produced an empty 200; a missing `ack_nonce` produced 400 before the proof was read; the underlying JWS check accepted both receipts against the prototype's JWKS and the target digest matched before the grant-named verifier existed.

## Limitations (explicit; preserved, not softened)

- **Experimental implementation only.** The prototype exercised an existing revocation route on a **non-shipping test branch**; it is not a deployment.
- **Stubbed operations:** proof validation and revocation operations were stubbed. The run shows the receipt logic, not a deployment.
- **Response timing was not measured** (the store was mocked). The timing difference between a valid request (grant ended before the response) and a failed proof exists with or without a receipt; a receipt neither adds nor removes it.
- Receipt key ephemeral; receipts for the rerun were regenerated from the unchanged prototype commit.
- **This is NOT institutional or production adoption** by Fraunhofer FOKUS or by any other party. It is an independent experimental implementation and a reported cross-implementation verification result.

## Evidence status

Results about the prototype and the rerun are **Ilja-reported**. The correction commit's contents and the 92-test suite are **Arjun-reported**, with Ilja reporting he observed the suite passing (92) during his rerun. Relationship to the draft: the mechanism is that of Appendix A of revocation-acknowledgement -04 plus the reference implementation in this repository.
