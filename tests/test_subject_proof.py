"""Frozen cases SP-1..SP-12 for the subject-proof revocation model.

Expectations were frozen in docs/subject-proof-revocation-EXPECTED.md
before the implementation was written. Synthetic state only.
"""
import pytest

from revocation_ack.subject_proof import SubjectProofServer
from revocation_ack.verify import verify_grant_acknowledgement

ISS = "https://as.example.com"
CLIENT = ("client-a", "secret-a")


@pytest.fixture
def server():
    return SubjectProofServer(issuer=ISS, clients={CLIENT[0]: CLIENT[1]})


def proof_for(server, subject="user-1", client=CLIENT[0]):
    """A grant whose live token serves as the subject proof."""
    grant = server.create_grant(subject, client)
    token = server.issue_token(grant)
    return grant, token


def test_sp1_ends_grant_with_live_token(server):
    _, proof = proof_for(server)
    target = server.create_grant("user-1", CLIENT[0])
    live = server.issue_token(target)
    r = server.revoke_subject_proof(*CLIENT, proof, target)
    assert r.status == 200
    assert server.grant_ended(target)
    assert server.introspect(live) == {"active": False}
    assert server.issue_token(target) is None


def test_sp2_ends_grant_with_no_live_token(server):
    _, proof = proof_for(server)
    target = server.create_grant("user-1", CLIENT[0])
    r = server.revoke_subject_proof(*CLIENT, proof, target)
    assert r.status == 200
    assert server.grant_ended(target)
    assert server.issue_token(target) is None


def test_sp3_unrelated_grant_untouched(server):
    _, proof = proof_for(server)
    target = server.create_grant("user-1", CLIENT[0])
    other = server.create_grant("user-1", CLIENT[0])
    server.revoke_subject_proof(*CLIENT, proof, target)
    assert not server.grant_ended(other)
    assert server.issue_token(other) is not None


def test_sp4_proof_grant_never_ended(server):
    own, proof = proof_for(server)
    r = server.revoke_subject_proof(*CLIENT, proof, own)
    assert r.status == 200
    assert not server.grant_ended(own)
    assert server.introspect(proof) == {"active": True}


def test_sp5_invalid_proof_no_mutation(server):
    target = server.create_grant("user-1", CLIENT[0])
    r = server.revoke_subject_proof(*CLIENT, "not-a-token", target)
    assert r.status == 200
    assert not server.grant_ended(target)


def test_sp6_unknown_and_foreign_values_select_nothing(server):
    _, proof = proof_for(server)
    for value in ("dlg-9999", "foreign-issuer-value"):
        r = server.revoke_subject_proof(*CLIENT, proof, value)
        assert r.status == 200
    assert not server.grant_ended("dlg-9999")


def test_sp7_other_subjects_grant_untouched(server):
    _, proof = proof_for(server, subject="user-1")
    theirs = server.create_grant("user-2", CLIENT[0])
    r = server.revoke_subject_proof(*CLIENT, proof, theirs)
    assert r.status == 200
    assert not server.grant_ended(theirs)


def test_sp8_already_ended_grant_uniform_200(server):
    _, proof = proof_for(server)
    target = server.create_grant("user-1", CLIENT[0])
    server.revoke_subject_proof(*CLIENT, proof, target)
    r = server.revoke_subject_proof(*CLIENT, proof, target)
    assert r.status == 200
    assert server.grant_ended(target)


def test_sp9_failed_client_auth_is_error(server):
    _, proof = proof_for(server)
    target = server.create_grant("user-1", CLIENT[0])
    r = server.revoke_subject_proof(CLIENT[0], "wrong", proof, target,
                                     ack_nonce="n-1")
    assert r.status == 401 and r.error == "invalid_client"
    assert r.receipt is None
    assert not server.grant_ended(target)


def test_sp10_temporary_failure_503_independent_of_match(server):
    _, proof = proof_for(server)
    target = server.create_grant("user-1", CLIENT[0])
    for value in (target, "dlg-9999"):
        r = server.revoke_subject_proof(*CLIENT, proof, value,
                                         store_available=False)
        assert r.status == 503
    assert not server.grant_ended(target)
    assert server.issue_token(target) is not None


def test_sp11_ordinary_rfc7009_path_unaffected(server):
    grant = server.create_grant("user-1", CLIENT[0])
    token = server.issue_token(grant)
    r = server.revoke_token_ordinary(*CLIENT, token)
    assert r.status == 200
    assert server.introspect(token) == {"active": False}
    assert not server.grant_ended(grant)


def test_sp12_receipt_attests_receipt_only(server):
    _, proof = proof_for(server)
    ending = server.create_grant("user-1", CLIENT[0])
    r1 = server.revoke_subject_proof(*CLIENT, proof, ending, ack_nonce="n-1")
    assert server.grant_ended(ending)
    unknown = "dlg-9999"
    r2 = server.revoke_subject_proof(*CLIENT, proof, unknown, ack_nonce="n-1")
    for resp, named in ((r1, ending), (r2, unknown)):
        receipt = verify_grant_acknowledgement(
            resp.receipt, server.jwks(), issuer=ISS, audience=CLIENT[0],
            nonce="n-1", dlg_id=named)
        # GrantReceipt is a received-only result: it carries a receipt
        # time and the selector digest, and no outcome or applied time.
        assert receipt.received_at is not None
        assert not hasattr(receipt, "applied_at")


# -- additive cases, frozen 2026-12-27 (steps 3 and 6, snapshots, controls) --

CLIENT_B = ("client-b", "secret-b")


@pytest.fixture
def two_client_server():
    return SubjectProofServer(
        issuer=ISS, clients={CLIENT[0]: CLIENT[1], CLIENT_B[0]: CLIENT_B[1]})


def test_sp13_proof_of_another_client_is_no_proof(two_client_server):
    s = two_client_server
    b_grant = s.create_grant("user-1", CLIENT_B[0])
    b_token = s.issue_token(b_grant)
    target = s.create_grant("user-1", CLIENT[0])
    before = s.state_snapshot()
    r = s.revoke_subject_proof(*CLIENT, b_token, target)
    assert r.status == 200
    assert s.state_snapshot() == before
    assert not s.grant_ended(target)


def test_sp14_delegated_token_is_no_proof(server):
    own = server.create_grant("user-1", CLIENT[0])
    delegated = server.issue_token(own, delegated=True)
    target = server.create_grant("user-1", CLIENT[0])
    before = server.state_snapshot()
    r = server.revoke_subject_proof(*CLIENT, delegated, target)
    assert r.status == 200
    assert server.state_snapshot() == before


def test_sp15_unknown_selector_changes_nothing_at_all(server):
    _, proof = proof_for(server)
    other = server.create_grant("user-1", CLIENT[0])
    live = server.issue_token(other)
    before = server.state_snapshot()
    for value in ("dlg-9999", "foreign-issuer-value"):
        r = server.revoke_subject_proof(*CLIENT, proof, value)
        assert r.status == 200
    assert server.state_snapshot() == before
    assert server.introspect(live) == {"active": True}


class _NoExclusion(SubjectProofServer):
    """Test-local variant: Processing step 4 removed. Not shipped code."""

    def _may_end(self, grant, proof):
        return grant.subject == proof.subject and not grant.ended


class _NoCallerBinding(SubjectProofServer):
    """Test-local variant: Verification step 3 removed. Not shipped code."""

    def _proof_usable(self, proof, client_id):
        return (not proof.revoked and not self.grant_ended(proof.dlg_id)
                and not proof.delegated)


def test_sp16_controls_against_the_real_model():
    # (a) without step 4, the SP-4 scenario ends the proof's own grant.
    s = _NoExclusion(issuer=ISS, clients={CLIENT[0]: CLIENT[1]})
    own, proof = proof_for(s)
    s.revoke_subject_proof(*CLIENT, proof, own)
    assert s.grant_ended(own) is True
    # (b) without step 3, the SP-13 scenario ends the target grant.
    s2 = _NoCallerBinding(
        issuer=ISS, clients={CLIENT[0]: CLIENT[1], CLIENT_B[0]: CLIENT_B[1]})
    b_grant = s2.create_grant("user-1", CLIENT_B[0])
    b_token = s2.issue_token(b_grant)
    target = s2.create_grant("user-1", CLIENT[0])
    s2.revoke_subject_proof(*CLIENT, b_token, target)
    assert s2.grant_ended(target) is True


# -- distinguisher baselines -------------------------------------------------

def test_baseline_token_set_model_fails_sp2():
    """A grant modelled as its live tokens has nothing to end in SP-2."""
    grants = {"g": {"tokens": set()}}
    def end(dlg):
        if not grants[dlg]["tokens"]:
            return False
        grants[dlg]["tokens"] = set()
        return True
    assert end("g") is False  # the frozen SP-2 expectation is an ending


def test_baseline_no_exclusion_model_fails_sp4():
    """Without Processing step 4, the proof's own grant gets ended."""
    grants = {"own": {"ended": False}}
    def end(dlg):
        grants[dlg]["ended"] = True
    end("own")
    assert grants["own"]["ended"] is True  # SP-4 requires it stay live
