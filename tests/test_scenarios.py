"""S1-S7, against EXPECTED.md, which was written first."""

import json

import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from conftest import TEST_KEY, basic, make_server, revoke
from revocation_ack import (
    EVENT_URI, MEDIA_TYPE, AuthorizationServer, ManualClock,
    VerificationError, classify, token_reference, verify_acknowledgement,
)
from revocation_ack.jws import b64u_decode, b64u_encode, decode_unverified, sign
from revocation_ack.verify import (
    AFTER_APPLIED, AFTER_RECEIVED_APPLIED_UNKNOWN, BEFORE_RECEIVED, BETWEEN,
)

TOKEN = "synthetic-token-a"
REF = token_reference(TOKEN)


def received_and_applied(server, clock):
    response = revoke(server)
    received = verify_acknowledgement(response.body, server.jwks())
    clock.set(1030)
    applied = verify_acknowledgement(server.collect_applied(received.txn), server.jwks())
    return response, received, applied


# S1 -----------------------------------------------------------------------

def test_s1_revoke_then_use_rejected_once_applied(server, clock):
    response = revoke(server)
    assert response.status == 200
    assert response.headers["Content-Type"] == MEDIA_TYPE
    assert TOKEN not in response.body

    ack = verify_acknowledgement(
        response.body, server.jwks(), issuer="https://as.example.com",
        audience="client-a", nonce="nonce-1", reference=REF,
    )
    assert ack.header == {"alg": "ES256", "typ": "secevent+jwt", "kid": "test-key-1"}
    assert ack.state == "received"
    # v0.2: the receipt time is toe, read under its meaningful name;
    # the revoking client is aud, the receiving server iss. The event
    # payload carries none of them.
    assert ack.received_at == 1000
    assert ack.applied_at is None
    assert ack.claims["toe"] == ack.claims["iat"] == 1000
    assert type(ack.claims["toe"]) is int and type(ack.claims["iat"]) is int
    assert sorted(ack.event) == ["nonce", "state", "token_reference"]
    assert "exp" not in ack.claims and "outcome" not in ack.event

    clock.set(1010)
    assert server.resource_server_accepts(TOKEN)  # has not learned yet
    assert server.collect_applied(ack.txn) is None
    clock.set(1030)
    assert not server.resource_server_accepts(TOKEN)

    clock.set(1045)  # collected late; iat moves, toe does not
    applied = verify_acknowledgement(server.collect_applied(ack.txn), server.jwks())
    assert applied.state == "applied"
    # v0.2: the applied acknowledgement states only the applied time
    # (its toe); it no longer restates the receipt time.
    assert applied.received_at is None and applied.applied_at == 1030
    assert sorted(applied.event) == ["nonce", "state", "token_reference"]
    assert applied.claims["toe"] == 1030 and applied.claims["iat"] == 1045
    assert applied.txn == ack.txn
    assert applied.event["nonce"] == "nonce-1"
    assert applied.token_reference == REF


# S2 -----------------------------------------------------------------------

@pytest.mark.parametrize("when,expected", [
    (999, BEFORE_RECEIVED),
    (1000, BETWEEN),      # the request had been received
    (1015, BETWEEN),
    (1029, BETWEEN),      # v0.2: integer times; no fractional boundary
    (1030, AFTER_APPLIED),  # the resource server knew
    (1031, AFTER_APPLIED),
])
def test_s2_race_classification(server, clock, when, expected):
    _, received, applied = received_and_applied(server, clock)
    assert classify(when, REF, received, applied) == expected


def test_s2_without_applied_acknowledgement(server, clock):
    _, received, _ = received_and_applied(server, clock)
    assert classify(999, REF, received) == BEFORE_RECEIVED
    # No applied artefact in hand: the verifier says so, it does not guess.
    assert classify(1015, REF, received) == AFTER_RECEIVED_APPLIED_UNKNOWN
    assert classify(9999, REF, received) == AFTER_RECEIVED_APPLIED_UNKNOWN


def test_s2_execution_for_another_token_is_not_classified(server, clock):
    _, received, applied = received_and_applied(server, clock)
    with pytest.raises(VerificationError):
        classify(1015, token_reference("synthetic-token-b"), received, applied)


# (c) integer times ---------------------------------------------------------

def _hand_signed_ack(toe, iat):
    claims = {
        "iss": "https://as.example.com", "iat": iat, "jti": "ack-hand",
        "aud": "client-a", "txn": "txn-hand", "toe": toe,
        "events": {EVENT_URI: {"state": "received", "token_reference": REF,
                               "nonce": "nonce-1"}},
    }
    return sign(claims, TEST_KEY, "test-key-1")


def test_integer_times_enforced(server):
    jwks = server.jwks()
    # Properly signed, but a float NumericDate: rejected in v0.2.
    with pytest.raises(VerificationError, match="integer"):
        verify_acknowledgement(_hand_signed_ack(1000.0, 1000), jwks)
    with pytest.raises(VerificationError, match="integer"):
        verify_acknowledgement(_hand_signed_ack(1000, 1000.5), jwks)
    assert verify_acknowledgement(_hand_signed_ack(1000, 1000), jwks)


def test_integer_execution_time_enforced(server, clock):
    _, received, applied = received_and_applied(server, clock)
    with pytest.raises(VerificationError, match="integer"):
        classify(1015.5, REF, received, applied)


# S3 -----------------------------------------------------------------------

def test_s3_replay_for_a_different_token_or_request(server):
    body = revoke(server).body
    jwks = server.jwks()
    with pytest.raises(VerificationError, match="token reference"):
        verify_acknowledgement(body, jwks, reference=token_reference("synthetic-token-b"))
    with pytest.raises(VerificationError, match="nonce"):
        verify_acknowledgement(body, jwks, nonce="nonce-2")
    with pytest.raises(VerificationError, match="audience"):
        verify_acknowledgement(body, jwks, audience="client-b")
    # The signature was genuine throughout; the bindings did the work.
    assert verify_acknowledgement(body, jwks, nonce="nonce-1", reference=REF)


# S4 -----------------------------------------------------------------------

def _resign_nothing(compact, mutate):
    head, payload, signature = compact.split(".")
    claims = json.loads(b64u_decode(payload))
    mutate(claims)
    forged = b64u_encode(json.dumps(claims, separators=(",", ":"), sort_keys=True).encode())
    return f"{head}.{forged}.{signature}"


def test_s4_tampered_payload_rejected(server):
    body = revoke(server).body
    earlier = _resign_nothing(body, lambda c: c.update(toe=1))
    with pytest.raises(VerificationError, match="signature"):
        verify_acknowledgement(earlier, server.jwks())


def test_s4_wrong_key_rejected(server, clock):
    body = revoke(server).body
    other = AuthorizationServer(clients={}, clock=clock,
                                signing_key=ec.generate_private_key(ec.SECP256R1()))
    with pytest.raises(VerificationError, match="signature"):
        verify_acknowledgement(body, other.jwks())


@pytest.mark.parametrize("header", [
    {"alg": "none", "typ": "secevent+jwt", "kid": "test-key-1"},
    {"alg": "HS256", "typ": "secevent+jwt", "kid": "test-key-1"},
    {"alg": "ES256", "typ": "JWT", "kid": "test-key-1"},
    {"alg": "ES256", "typ": "secevent+jwt", "kid": "unknown"},
])
def test_s4_algorithm_typing_and_key_confusion_rejected(server, header):
    _, payload, signature = revoke(server).body.split(".")
    forged_head = b64u_encode(json.dumps(header).encode())
    with pytest.raises(VerificationError):
        verify_acknowledgement(f"{forged_head}.{payload}.{signature}", server.jwks())


# S5 -----------------------------------------------------------------------

def _three_requests(server):
    """Own valid token, unknown token, another client's real token."""
    return {
        "own": revoke(server, "synthetic-token-a", nonce="n-own"),
        "unknown": revoke(server, "no-such-token", nonce="n-unknown"),
        "foreign": revoke(server, "synthetic-token-b", nonce="n-foreign"),
    }


def _shape(response, jwks):
    ack = verify_acknowledgement(response.body, jwks)
    return {
        "status": response.status,
        "content_type": response.headers.get("Content-Type"),
        "header": ack.header,
        "claim_names": sorted(ack.claims),
        "event_names": sorted(ack.event),
        "state": ack.state,
        "issuer": ack.claims["iss"],
        "audience": ack.claims["aud"],
        "outcome": ack.event.get("outcome"),
    }, ack


def test_s5_option_a_gives_away_nothing(server, clock):
    responses = _three_requests(server)
    shapes = {name: _shape(r, server.jwks())[0] for name, r in responses.items()}
    # Identical in every respect the client did not itself supply.
    assert shapes["own"] == shapes["unknown"] == shapes["foreign"]
    assert shapes["own"]["status"] == 200 and shapes["own"]["outcome"] is None
    # And the foreign token was not touched.
    clock.set(5000)
    assert server.resource_server_accepts("synthetic-token-b")
    assert not server.resource_server_accepts("synthetic-token-a")


def test_s5_option_b_is_an_oracle(clock):
    server = make_server(clock, include_outcome=True)
    responses = _three_requests(server)
    outcomes = {name: _shape(r, server.jwks())[0]["outcome"]
                for name, r in responses.items()}
    # Unknown and foreign still look alike, by design. But a live token
    # of your own is now distinguishable from both, which RFC 7009's
    # uniform 200 never allowed: present a candidate, learn if it is real.
    assert outcomes == {"own": "token_revoked", "unknown": "no_action",
                        "foreign": "no_action"}


def test_s5_applied_acknowledgement_availability_is_outcome_bearing(server, clock):
    """The residue, asserted rather than hidden.

    A receipt can be uniform because receipt is always true. An applied
    acknowledgement exists only where a revocation took effect, so
    asking for one distinguishes the cases option A kept alike.
    """
    acks = {name: verify_acknowledgement(r.body, server.jwks())
            for name, r in _three_requests(server).items()}
    clock.set(5000)
    available = {name: server.collect_applied(a.txn) is not None
                 for name, a in acks.items()}
    assert available == {"own": True, "unknown": False, "foreign": False}


# S6 -----------------------------------------------------------------------

@pytest.mark.parametrize("accept", [None, "*/*", "application/json", "text/html, */*;q=0.8"])
def test_s6_client_that_ignores_the_body_works_unchanged(clock, accept):
    server = make_server(clock)
    response = revoke(server, nonce=None, accept=accept)
    assert response.status == 200
    assert response.body == ""
    clock.set(1030)
    assert not server.resource_server_accepts(TOKEN)


def test_s6_explicit_ask_among_other_types(server):
    response = revoke(server, accept="application/json, application/secevent+jwt;q=0.9")
    assert response.headers["Content-Type"] == MEDIA_TYPE


def test_s6_asking_without_a_nonce_revokes_nothing(server, clock):
    response = revoke(server, nonce=None)
    assert response.status == 400
    clock.set(5000)
    assert server.resource_server_accepts(TOKEN)


# S7 -----------------------------------------------------------------------

def test_s7a_relayed_ack_verifies_for_a_second_party(server):
    """Hop 1: client-a revokes and keeps the ack. Hop 2: client-a hands
    the artefact to the resource owner it acted for, who verifies it
    with the server's published keys. The expected audience is the
    revoking client, client-a — not the presenter, who is not named
    anywhere in the artefact."""
    body = revoke(server).body
    relayed = verify_acknowledgement(
        body, server.jwks(), issuer="https://as.example.com",
        audience="client-a", nonce="nonce-1", reference=REF,
    )
    assert relayed.claims["aud"] == "client-a"
    assert relayed.received_at == 1000


def test_s7b_altered_relay_fails_at_the_second_hop(server):
    body = revoke(server).body
    head, payload, signature = body.split(".")
    altered = f"{head}.{payload[:-1]}{'A' if payload[-1] != 'A' else 'B'}.{signature}"
    with pytest.raises(VerificationError):
        verify_acknowledgement(altered, server.jwks(), audience="client-a")


def test_s7c_second_party_can_order_from_relayed_acks(server, clock):
    _, received, applied = received_and_applied(server, clock)
    # Both artefacts relayed; the second party classifies with the
    # same boundaries as S2.
    assert classify(999, REF, received, applied) == BEFORE_RECEIVED
    assert classify(1000, REF, received, applied) == BETWEEN
    assert classify(1015, REF, received, applied) == BETWEEN
    assert classify(1030, REF, received, applied) == AFTER_APPLIED


def test_s7d_relayed_ack_is_not_addressed_to_its_holder(server):
    body = revoke(server).body
    # Presented as if issued to the holder (or to any other client):
    # rejected on audience. Holding the artefact does not make the
    # holder its audience.
    with pytest.raises(VerificationError, match="audience"):
        verify_acknowledgement(body, server.jwks(), audience="client-b")
    with pytest.raises(VerificationError, match="audience"):
        verify_acknowledgement(body, server.jwks(), audience="resource-owner")


# Errors that stay errors --------------------------------------------------

def test_bad_credentials_and_missing_token(server):
    bad = server.handle("POST", "/revoke",
                        {"Authorization": "Basic " + "Y2xpZW50LWE6d3Jvbmc=",
                         "Accept": MEDIA_TYPE},
                        "token=synthetic-token-a&ack_nonce=n")
    assert bad.status == 401 and "secevent" not in bad.body
    missing = server.handle("POST", "/revoke", {"Authorization": basic()}, "")
    assert missing.status == 400
    assert server.handle("GET", "/revoke", {}).status == 405


def test_invalid_token_type_hint_is_ignored(server, clock):
    response = revoke(server, token_type_hint="nonsense")
    assert response.status == 200
    clock.set(1030)
    assert not server.resource_server_accepts(TOKEN)


def test_acknowledgement_never_contains_the_token(server):
    _, claims = decode_unverified(revoke(server).body)
    assert TOKEN not in json.dumps(claims)
    assert claims["events"][EVENT_URI]["token_reference"].startswith("sha256:")
