"""Synthetic SETs only. No grant store, proof processing or enforcement."""
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from revocation_ack import EVENT_URI, VerificationError, jws, verify_acknowledgement
from revocation_ack import verify_grant_acknowledgement as verify_grant
from test_candidate04 import ISS, digest

TARGET = "kuJ0Bo4br5aS67MAwkmuPmMRL5VDOue4dHu2mgA3F2M"
EXPECTED = dict(issuer=ISS, audience="client-a", nonce="n-1", dlg_id=TARGET)


@pytest.fixture
def signer():
    key = ec.generate_private_key(ec.SECP256R1())
    jwks = {"keys": [jws.public_jwk(key, "demo")]}

    def sign(*, event=None, claims=None, omit=()):
        payload = dict(state="received", nonce="n-1", target_type="dlg_id",
                       target_digest=digest("dlg_id", TARGET))
        payload.update(event or {})
        for name in omit:
            del payload[name]
        body = dict(iss=ISS, aud="client-a", iat=101, toe=100, jti="j-1",
                    txn="r-1", events={EVENT_URI: payload})
        body.update(claims or {})
        return jws.sign(body, key, "demo"), jwks

    return sign


def test_token_api_stays_token_only(signer):
    signed, keys = signer()
    jws.verify(signed, keys)
    with pytest.raises(VerificationError, match="missing event field 'token_reference'"):
        verify_acknowledgement(signed, keys)


def test_two_received_receipts(signer):
    # The verifier never receives proof or outcome information.
    first = verify_grant(*signer(), **EXPECTED)
    second = verify_grant(*signer(claims=dict(jti="j-2", txn="r-2", iat=103, toe=102)),
                          **EXPECTED)
    assert first.target_digest == second.target_digest == digest("dlg_id", TARGET)
    assert (first.received_at, second.received_at) == (100, 102)
    assert first.txn != second.txn


@pytest.mark.parametrize("field", EXPECTED)
@pytest.mark.parametrize("value", [None, "", "different"])
def test_request_context(signer, field, value):
    with pytest.raises(VerificationError):
        verify_grant(*signer(), **{**EXPECTED, field: value})


@pytest.mark.parametrize("change", [
    dict(event={"state": "applied"}),
    dict(event={"target_type": "act_sub"}),
    dict(event={"target_digest": "sha256:00"}),
    dict(event={"target_digest": digest("act_sub", TARGET)}),
    dict(event={"target_digest": digest("dlg_id", TARGET.upper())}),
    dict(event={"target_digest": None}),
    dict(event={"token_reference": "extra"}),
    dict(event={"subject_proof_token": "extra"}),
    dict(event={"token_reference": "token"}, omit=("target_type", "target_digest")),
    dict(omit=("target_type",)), dict(omit=("target_digest",)),
    dict(omit=("nonce",)), dict(claims={"sub": "extra"}),
    dict(claims={"exp": 1000}), dict(claims={"txn": ""}),
    dict(claims={"jti": None}), dict(claims={"toe": 102}),
    dict(claims={"iat": True}), dict(claims={"events": {}}),
])
def test_signed_but_out_of_profile(signer, change):
    with pytest.raises(VerificationError):
        verify_grant(*signer(**change), **EXPECTED)


def test_mixed_targets_rejected_by_token_api_too(signer):
    with pytest.raises(VerificationError, match="mixed"):
        verify_acknowledgement(*signer(event={"token_reference": "a"}))


def test_unrelated_signing_key(signer):
    other = ec.generate_private_key(ec.SECP256R1())
    signed, _ = signer()
    with pytest.raises(VerificationError, match="signature"):
        verify_grant(signed, {"keys": [jws.public_jwk(other, "demo")]}, **EXPECTED)


def test_issuer_scopes_digest_even_when_issuer_claim_matches(signer):
    expected = dict(EXPECTED, issuer="https://other.synthetic.example")
    signed = signer(claims={"iss": expected["issuer"]})
    with pytest.raises(VerificationError, match="digest"):
        verify_grant(*signed, **expected)


def test_no_selector_normalization(signer):
    value = TARGET + "-é"
    signed = signer(event={"target_digest": digest("dlg_id", value)})
    verify_grant(*signed, **dict(EXPECTED, dlg_id=value))
    with pytest.raises(VerificationError, match="digest"):
        verify_grant(*signed, **dict(EXPECTED, dlg_id=TARGET + "-e\u0301"))
