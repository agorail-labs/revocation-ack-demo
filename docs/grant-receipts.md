# Verifying a single-grant receipt

Experimental verifier for a narrow interpretation of [revision -04, §6](https://www.ietf.org/archive/id/draft-garg-oauth-revocation-acknowledgement-04.txt).
The draft leaves the wire representation open. This branch fixes a convention for
interoperability testing. The token API, command line and demo server remain
token-oriented. No grant issuance endpoint is included.

## Run against a test issuer

Install the package with `python3 -m pip install -e '.[test]'`. Call the
Python API with the compact SET, the issuer's trusted public JWKS dictionary
and values saved with the original request. Never supply proof material.

```python
from revocation_ack import verify_grant_acknowledgement

receipt = verify_grant_acknowledgement(
    compact, jwks, issuer=expected_issuer, audience=calling_client_id,
    nonce=sent_ack_nonce, dlg_id=presented_dlg_id,
)
print(receipt.received_at, receipt.txn, receipt.target_digest)
```

Choose the API from the original request. Use verify_acknowledgement with an
expected token reference for a token request. Do not retry a failed verification
under the other profile. Mixed target representations are rejected by both.

## Comparison contract

* Use the demo ES256 SET with typ secevent+jwt, kid and the single event
  urn:example:oauth:revocation-acknowledgement. Claims are exactly iss, aud
  (single client string), iat, jti, toe, txn and events. The two times are
  integer NumericDates with toe at or before iat. Both jti and txn are nonempty
  strings. No subject, proof, expiry or outcome fields are accepted.
* Event fields are exactly state ("received"), nonce (the request's ack_nonce),
  target_type ("dlg_id") and target_digest. The signing issuer is also the
  assigning issuer. This profile fixes the encoding out of band. Concatenate
  iss, the literal |dlg_id| and the presented selector string. Encode as UTF-8
  without normalization. Prefix the lowercase SHA-256 hex digest with sha256:.
  Issuer strings cannot contain a vertical bar. No raw grant ID is added.
* Use only a high-entropy single-grant identifier. Entropy is an issuer-side
  precondition, not inferable from a sample. No act_sub, cross-issuer mapping,
  low-entropy scheme, replay cache or application-time classification is defined.
  Use fresh nonces in real requests. A receipt proves neither recognition nor effect.

## Reproduce locally

Run `python3 -m pytest -q tests/test_grant_receipt.py` and
`python3 -m pytest -q` from the repository root. Tests create synthetic signed
receipts with an ephemeral test key and compare against the original C04 model.
They check receipt processing only. They do not measure timing, validate a proof,
perform revocation or demonstrate third-party interoperability.
