"""Synthetic regression model for the IA-T3/IA-T8 conflict.

These tests exercise a small SYNTHETIC model of the proposed evidence
properties (cases IA-R1..IA-R6 in
vectors/interop-synthetic/revocation-ack-regression-ilja-2026-12-16.json),
prompted by Ilja Radusch's independent assessment of 2026-12-16.

They test ONLY the properties stated in those cases, inside this model.
They are NOT production behaviour, NOT independent validation, and NOT
conformance results for any implementation, including the demonstration
in this repository.
"""

import hashlib
import json
from pathlib import Path

ISS = "https://as.synthetic.example"
CASES_FILE = (
    Path(__file__).resolve().parent.parent
    / "vectors" / "interop-synthetic"
    / "revocation-ack-regression-ilja-2026-12-16.json"
)


def digest(selector_type, value):
    """Typed, issuer-scoped digest of a value AS PRESENTED."""
    canon = f"{ISS}|{selector_type}|{value}".encode()
    return "sha256:" + hashlib.sha256(canon).hexdigest()


def ack_for_token(token, request_id):
    """Received-only ack for a TOKEN-named request.

    Binds only the presented value. Deliberately has no access to any
    server-side token->grant lookup, so its fields cannot depend on
    recognition.
    """
    return {
        "iss": ISS,
        "request_id": request_id,
        "received_time": 1900000000,
        "target_digest": digest("token", token),
        "target_type": "token",
    }


def ack_for_grant_selector(dlg_id, request_id):
    """Received-only ack for a GRANT-named request (presented selector)."""
    return {
        "iss": ISS,
        "request_id": request_id,
        "received_time": 1900000000,
        "target_digest": digest("dlg_id", dlg_id),
        "target_type": "dlg_id",
    }


def test_cases_file_present_and_synthetic():
    data = json.loads(CASES_FILE.read_text())
    assert "SYNTHETIC" in data["meta"]["synthetic_data"]
    assert [c["id"] for c in data["cases"]] == [
        "IA-R1-no-recognition-leak-token-named",
        "IA-R2-presented-selector-binding",
        "IA-R3-two-grants-distinguishable",
        "IA-R4-stable-identity-no-linkage-artifact",
        "IA-R5-changing-state-requires-linkage",
        "IA-R6-missing-or-unauthorized-linkage-unknown",
        "IA-R7-uniform-path-uniform-issuance",
        "IA-R8-distinguishable-error-path-no-receipt-on-error",
        "IA-R9-client-auth-vs-subject-proof-gates",
        "IA-R10-intermediary-presentation",
    ]


# (a) IA-R1 -----------------------------------------------------------------

def test_r1_known_and_unknown_token_acks_have_identical_fields():
    known = ack_for_token("SYNTHETIC-TOKEN-KNOWN", "req-1")
    unknown = ack_for_token("SYNTHETIC-TOKEN-NEVER-ISSUED", "req-2")
    assert set(known) == set(unknown)
    assert not any("grant" in k for k in known)
    # Only the presented-value digest and the request id may differ.
    differing = {k for k in known if known[k] != unknown[k]}
    assert differing == {"target_digest", "request_id"}


# (b) IA-R2 -----------------------------------------------------------------

def test_r2_presented_selector_binds_without_enrichment():
    ack = ack_for_grant_selector("SYNTHETIC-DLG-1", "req-3")
    # A verifier holding the presented selector recomputes the binding.
    assert ack["target_digest"] == digest("dlg_id", "SYNTHETIC-DLG-1")
    assert ack["target_digest"] != digest("dlg_id", "SYNTHETIC-DLG-2")
    # No server-resolved grant id, no proof-token or auth-material digest.
    assert set(ack) == {"iss", "request_id", "received_time",
                        "target_digest", "target_type"}


# (c) IA-R3 -----------------------------------------------------------------

def test_r3_two_grants_same_subject_and_actor_are_distinguishable():
    # Same sub, same act.sub/client; distinct AS-minted selectors.
    g1 = ack_for_grant_selector("SYNTHETIC-DLG-1", "req-4")
    g2 = ack_for_grant_selector("SYNTHETIC-DLG-2", "req-5")
    assert g1["target_digest"] != g2["target_digest"]


# (d) IA-R4 -----------------------------------------------------------------

def test_r4_stable_identity_joins_directly_without_linkage_artifact():
    pre = {"iss": ISS, "dlg_id": "SYNTHETIC-DLG-1", "state": "active"}
    post = {"iss": ISS, "dlg_id": "SYNTHETIC-DLG-1", "state": "revoked"}
    # Join needs nothing beyond the stable identity itself.
    assert (pre["iss"], pre["dlg_id"]) == (post["iss"], post["dlg_id"])


# (e)+(f) IA-R5 / IA-R6 ------------------------------------------------------

def _state_ref(mandate_state):
    return "sha256:" + hashlib.sha256(mandate_state.encode()).hexdigest()


def _join_changing_refs(ref_pre, ref_post, linkage):
    """Return 'established' only with an authorized linkage artifact
    naming both references under one stable authority; else 'unknown'."""
    if linkage is None:
        return "unknown"
    if linkage.get("issuer") != ISS:
        return "unknown"
    if {linkage.get("ref_pre"), linkage.get("ref_post")} != {ref_pre, ref_post}:
        return "unknown"
    return "established"


def test_r5_changing_state_ref_requires_and_uses_linkage():
    ref_pre = _state_ref("mandate:M1|revocation_state:active")
    ref_post = _state_ref("mandate:M1|revocation_state:revoked")
    assert ref_pre != ref_post  # state-hash-only join fails for the true pair
    linkage = {"issuer": ISS, "stable_authority": "M1",
               "ref_pre": ref_pre, "ref_post": ref_post}
    assert _join_changing_refs(ref_pre, ref_post, linkage) == "established"


def test_r6_missing_or_unauthorized_linkage_is_unknown():
    ref_pre = _state_ref("mandate:M1|revocation_state:active")
    ref_post = _state_ref("mandate:M1|revocation_state:revoked")
    assert _join_changing_refs(ref_pre, ref_post, None) == "unknown"
    forged = {"issuer": "https://attacker.synthetic.example",
              "stable_authority": "M1", "ref_pre": ref_pre, "ref_post": ref_post}
    assert _join_changing_refs(ref_pre, ref_post, forged) == "unknown"
    incomplete = {"issuer": ISS, "stable_authority": "M1",
                  "ref_pre": ref_pre, "ref_post": _state_ref("mandate:M2|x")}
    assert _join_changing_refs(ref_pre, ref_post, incomplete) == "unknown"


# (g)-(j) IA-R7..IA-R10: issuance boundary and presentation ---------------
# From Ilja Radusch's second email, 2026-12-16T08:36:11Z. His rule, in his
# words: "the AS issues a receipt exactly when it returns its uniform
# success response, and never with an error response."

UNIFORM = "uniform-200"
ERROR = "error-401-invalid_client"


def issue(client_authenticated, response_kind, proof_valid=None):
    """Synthetic issuance model following Ilja's boundary.

    Client authentication and subject-proof validation are separate
    gates. On his uniform grant-named path, a proof failure does NOT
    change the response kind (still the uniform 200), so a receipt
    issues; only a distinguishable error response excludes a receipt.
    """
    if not client_authenticated:
        return {"response": ERROR, "receipt": False}
    return {"response": response_kind, "receipt": response_kind == UNIFORM}


def test_r7_uniform_path_issues_receipt_for_all_authenticated_outcomes():
    outcomes = ["own token", "unknown token", "another client's token",
                "repeat", "unknown dlg_id", "proof not a token",
                "another client's proof", "delegated token as proof",
                "valid request"]
    for _ in outcomes:
        r = issue(client_authenticated=True, response_kind=UNIFORM)
        assert r["receipt"] is True


def test_r8_error_response_never_carries_a_receipt():
    r = issue(client_authenticated=False, response_kind=ERROR)
    assert r["response"] == ERROR and r["receipt"] is False


def test_r9_client_auth_and_subject_proof_are_separate_gates():
    # auth pass + proof valid -> uniform 200 -> receipt
    assert issue(True, UNIFORM, proof_valid=True)["receipt"] is True
    # auth pass + proof INVALID -> still uniform 200 on this path -> receipt
    assert issue(True, UNIFORM, proof_valid=False)["receipt"] is True
    # auth FAIL (proof irrelevant) -> distinguishable error -> no receipt
    assert issue(False, ERROR, proof_valid=True)["receipt"] is False
    assert issue(False, ERROR, proof_valid=False)["receipt"] is False


def test_r10_received_only_receipt_must_not_be_presented_as_effect():
    def compliant(presentation_label):
        return presentation_label in {"request received",
                                      "revocation request received"}

    assert compliant("revocation request received")
    assert not compliant("disconnected")
    assert not compliant("revoked")
    assert not compliant("grant ended")
