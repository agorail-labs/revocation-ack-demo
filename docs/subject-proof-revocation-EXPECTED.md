# Subject-proof revocation — frozen expectations (freeze before implementation)

Source specifications (pinned):

- draft-radusch-oauth-subject-proof-04 — official text SHA-256
  7d9b51941a46168072c893ce16b1719601d945a6edae446081d6a5a7b678b039;
  source commit ce18fa348f9d9a564ea218b4ecf813b43ceb5436.
- draft-garg-oauth-grant-identifier-01 — posted text SHA-256
  ccf9f2f5dc5080d3a9cf27b79c0dc46e6f7799585b443244d29d89b571f016a4.
- draft-garg-oauth-revocation-acknowledgement-04 — posted 20 Dec 2026.

Scope: Section "Revocation" (Request, Processing, Effect of
Revocation) of subject-proof -04, in-process model only. The subject
proof token is modelled as a live access token issued by this AS for
the proven subject, presented by an authenticated client (the -04
Verification section's full step list is an explicit assumption, not
implemented here). The grant-named signed acknowledgement
(revocation-acknowledgement -04) is integrated for requests that ask
for it, reusing the existing grant-named receipt machinery.

Frozen cases (all must hold; historical suites must pass unchanged):

- SP-1: valid proof; dlg_id names the subject's grant with a live
  token → HTTP 200; the grant is ended; its tokens are revoked;
  later issuance under it is refused; introspection of its token
  returns inactive.
- SP-2: valid proof; dlg_id names the subject's grant with NO live
  token → HTTP 200; the grant is ended; a later assertion under it
  is refused. (A token-set model of a grant fails this case.)
- SP-3: an unrelated grant of the same subject is untouched and
  still issues.
- SP-4: dlg_id names the grant the subject proof token belongs to →
  HTTP 200; that grant is NOT ended (Processing step 4).
  (A model without the proof-grant exclusion fails this case.)
- SP-5: invalid proof → HTTP 200; no state changes.
- SP-6: unknown dlg_id, including a value assigned by another
  issuer → HTTP 200; no state changes; the value is interpreted in
  the local namespace only.
- SP-7: dlg_id names another subject's grant → HTTP 200; that grant
  is untouched.
- SP-8: dlg_id names an already-ended grant → HTTP 200; no change.
- SP-9: failed client authentication → RFC 7009 error response
  (not 200); no state changes; no receipt.
- SP-10: the AS temporarily cannot determine the subject's grants →
  HTTP 503 whether or not dlg_id matches; no termination; after
  recovery the grant is still live.
- SP-11: an ordinary RFC 7009 request (token parameter, no
  subject_proof_token) follows the existing path, unaffected.
- SP-12: when an acknowledgement is requested for a subject-proof
  revocation, the grant-named receipt verifies with the existing
  grant-named verifier and attests receipt of the request only; it
  does not encode whether the grant ended (checked on both an
  ending and a non-ending request).

Non-claims: no full conformance with subject-proof -04 (Verification
and Introspection sections are modelled only as far as stated), no
interoperability result, no production readiness.
