"""Synthetic model for candidate -04 cases C04-2, C04-3 (negative leg),
and C04-5 — the three cases that previously had semantic-level coverage
only (gap G1 of the 2026-12-20 readiness review).

Expected outcomes were frozen in writing before implementation
(G1-FREEZE.md, 2026-12-20 publication package).

These tests exercise a small SYNTHETIC model of the candidate
extension's stated properties. They are NOT production behaviour, NOT
independent validation, and NOT conformance results for any
implementation. They do not re-grade the independent verdicts recorded
by Ilja Radusch (Fraunhofer FOKUS) on 2026-12-16.
"""

import hashlib
import json
import secrets
from pathlib import Path

ISS = "https://as.synthetic.example"
CASES_FILE = (
    Path(__file__).resolve().parent.parent
    / "vectors" / "interop-synthetic"
    / "revocation-ack-candidate04-2026-12-20.json"
)


def digest(selector_type, value):
    """Typed, issuer-scoped digest of a value AS PRESENTED."""
    canon = f"{ISS}|{selector_type}|{value}".encode()
    return "sha256:" + hashlib.sha256(canon).hexdigest()


def plain_digest(value):
    """Plain SHA-256 over the value alone (the C04-3 construction)."""
    return hashlib.sha256(value.encode()).hexdigest()


# Selector classification, per the candidate text: dlg_id designates a
# single grant; act_sub is set-valued (ends every live grant of the
# client for the proven subject; two connections of one agent client
# share one act_sub).
SELECTOR_SCOPE = {"dlg_id": "single-grant", "act_sub": "set-valued"}


def issue_single_grant_ack(selector_type, selector_value, request_id):
    """Return a received-only ack for an in-scope selector, else None."""
    if SELECTOR_SCOPE.get(selector_type) != "single-grant":
        return None
    return {
        "iss": ISS,
        "request_id": request_id,
        "received_time": 1900000000,
        "target_digest": digest(selector_type, selector_value),
        "target_type": selector_type,
    }


def test_cases_file_present_and_synthetic():
    data = json.loads(CASES_FILE.read_text())
    assert "SYNTHETIC" in data["meta"]["synthetic_data"]
    assert [c["id"] for c in data["cases"]] == [
        "C04-2-act-sub-exclusion",
        "C04-3-low-entropy-negative-leg",
        "C04-5-intermediary-keeping",
    ]


# C04-2: act_sub exclusion ------------------------------------------------

def test_c04_2_act_sub_yields_no_single_grant_ack():
    # E1: set-valued selector -> no conforming single-grant ack.
    assert issue_single_grant_ack("act_sub", "SYNTHETIC-ACT-SUB-1", "req-a") is None
    # E2: single-grant selector -> ack issued.
    ack = issue_single_grant_ack("dlg_id", "SYNTHETIC-DLG-1", "req-b")
    assert ack is not None and ack["target_type"] == "dlg_id"


def test_c04_2_act_sub_digest_cannot_designate_one_grant():
    # E3: two connections of one agent client share one act_sub but sit
    # over different live grant sets; the presented-value digest is the
    # same for both, so an ack bound to it designates no single grant.
    grant_set_connection_1 = {"SYNTHETIC-DLG-1", "SYNTHETIC-DLG-2"}
    grant_set_connection_2 = {"SYNTHETIC-DLG-3"}
    assert grant_set_connection_1 != grant_set_connection_2
    assert digest("act_sub", "SYNTHETIC-ACT-SUB-1") == digest(
        "act_sub", "SYNTHETIC-ACT-SUB-1"
    )


# C04-3: low-entropy negative leg ------------------------------------------

# A small public candidate list, of the kind a registry would publish.
PUBLIC_CLIENT_IDS = [
    "agent-client.example",
    "billing-agent.example",
    "synthetic-public-client",
    "travel-agent.example",
]


def dictionary_reverse(target_hexdigest, candidates):
    """Hash the known candidates; return the recovered value or None."""
    for candidate in candidates:
        if plain_digest(candidate) == target_hexdigest:
            return candidate
    return None


def test_c04_3_low_entropy_selector_is_dictionary_reversible():
    # E4: the plain digest of a low-entropy/public selector hides
    # nothing — hashing the public candidates recovers the value.
    target = plain_digest("synthetic-public-client")
    assert dictionary_reverse(target, PUBLIC_CLIENT_IDS) == "synthetic-public-client"


def test_c04_3_high_entropy_selector_is_not_recovered():
    # E5: a 32-random-byte AS-minted selector (hex form) is not in any
    # feasible candidate list; the same procedure recovers nothing.
    high_entropy = secrets.token_hex(32)
    target = plain_digest(high_entropy)
    assert dictionary_reverse(target, PUBLIC_CLIENT_IDS) is None


def bind_plain_digest(selector_type, entropy_class, value):
    """Model rule: plain-digest binding only for high-entropy selectors.

    For low-entropy selectors the model refuses (exclusion). It does
    NOT substitute a keyed hash or an opaque reference: the candidate
    text picks no construction, and no construction is claimed here to
    give both public recomputability and hiding.
    """
    if entropy_class != "high":
        return None
    return digest(selector_type, value)


def test_c04_3_plain_digest_binding_refused_for_low_entropy():
    # E6: exclusion for low-entropy; permitted for high-entropy.
    assert bind_plain_digest("client_id", "low", "synthetic-public-client") is None
    assert bind_plain_digest("dlg_id", "high", "SYNTHETIC-DLG-1") is not None


# C04-5: intermediary delivery / keeping ------------------------------------

def test_c04_5_intermediary_joins_with_request_id_and_selector_only():
    # E7: the intermediary sent the grant-named request and keeps the
    # ack; it joins using the request identifier + the selector it
    # sent, recomputing the presented-selector digest.
    sent = {"request_id": "req-c", "selector_type": "dlg_id",
            "selector_value": "SYNTHETIC-DLG-9"}
    ack = issue_single_grant_ack("dlg_id", "SYNTHETIC-DLG-9", "req-c")
    kept = {"request_id": ack["request_id"], "ack": ack, "sent": sent}

    def joins(record, request_id, selector_type, selector_value):
        a = record["ack"]
        return (
            a["request_id"] == request_id
            and a["target_digest"] == digest(selector_type, selector_value)
        )

    assert joins(kept, "req-c", "dlg_id", "SYNTHETIC-DLG-9")
    assert not joins(kept, "req-other", "dlg_id", "SYNTHETIC-DLG-9")
    assert not joins(kept, "req-c", "dlg_id", "SYNTHETIC-DLG-OTHER")


def test_c04_5_intermediary_never_holds_tokens_and_keeping_is_not_effect():
    # E8: the intermediary's kept record contains no token value — it
    # never held the grant's tokens.
    ack = issue_single_grant_ack("dlg_id", "SYNTHETIC-DLG-9", "req-c")
    kept_record = {"request_id": ack["request_id"], "ack": ack}
    assert set(ack) == {"iss", "request_id", "received_time",
                        "target_digest", "target_type"}
    assert not any("token" in k and k != "target_type" for k in kept_record["ack"])

    # E9: keeping establishes receipt only; effect is unknown from the
    # ack alone (no field states or implies revocation/enforcement).
    def effect_status(ack):
        return ack.get("effect", "unknown")

    assert effect_status(ack) == "unknown"
