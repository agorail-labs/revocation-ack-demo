"""payment_binding.py — matched-payment binding-factor evaluation +
H2 / H2-R2 separation cases. CORRECTED implementation, 22 Dec 2026.

Implements exactly the semantics frozen in
EXPECTATIONS-REVISED-2026-12-22.md (frozen before this code; commit
history shows the freeze first). It supersedes the prepared, unexecuted
draft module of the same name from the addendum cycle, correcting the
three defects found by the 22 Dec 2026 static review:

* D1 — the ID factor is now isolated by case M3, an explicitly synthetic
  provider record (operation field op-B, A's receipt and digest). The
  duplicated presentations (P3 = P6-reject-id, P1 = P4-B) are executed
  once and mapped to their historical numbers in the run report.
* D2 — the digest is RECOMPUTED from the base receipt carried in the
  evidence, during verification; and the outcome field is validated:
  binding success and outcome establishment are separate findings, and
  establishment requires a present, final outcome value.
* D3 — the H2-R2 decision checks the authoritative current-state record
  for the same (iss, grant) and for its issuer-record source marker,
  returns INDETERMINATE (cannot decide) for wrong-grant, wrong-issuer,
  non-authoritative or unavailable records, and receives the payment
  request (action + amount) as an explicit input.

Second corrections (frozen in EXPECTATIONS-ADDENDUM-CURRENCY-TERMS-
2026-12-22.md, after the independent second-pass review of the module
above found both gaps outside the then-frozen cases):

* G1 — the H2-R2 decision compares the request currency against the
  terms currency before evaluating action or amount. A request in a
  different currency, or with no currency, is INDETERMINATE: the cap
  is denominated in the terms currency, no conversion is defined, and
  Denied would falsely assert the terms were evaluated and refused
  the request.
* G2 — an authoritative record whose current_terms is absent, None,
  not a mapping, or missing a field the decision reads yields
  INDETERMINATE, never an exception (the pre-correction code raised
  KeyError on a missing current_terms).

Model conventions follow the published grant-identity evaluation
(EXPECTATIONS.md frozen at 5184211; implementation at ba205b5):
synthetic data only; verdicts ESTABLISHED / NOT_ESTABLISHED /
INDETERMINATE; outcome queries additionally resolve a payment finding
of ESTABLISHED or UNRESOLVED (see the vocabulary separation in the
revised expectations, Part A).

Honest dependency (frozen, Part B): each base receipt embeds its
operation ID, so the receipt digest is computed over a document that
includes the operation ID. F-ID and F-DG are separately REPORTED
checks; they are NOT two independent protections, and nothing here
claims they are.

Canonicalisation: sorted-key compact JSON + SHA-256, the baseline
evaluation's convention. EMILIA specifies JCS; this synthetic model
does not claim JCS conformance, EMILIA conformance, full verifier
behaviour, or working-group adoption. It tests a subset of the binding
requirements discussed in EMILIA -09 section 7.

H2 / H2-R2 truthfulness note: both case functions read the shared
BASELINE_H2_FIXTURE below; NEITHER case function calls the other. The
fixture's verdicts are fixture assumptions reproducing the verified
baseline outputs (frozen expectations 5184211; implementation ba205b5;
23/23), labelled as such — they are not a fresh derivation.

Attribution: matched-payment scenario — Festus Jejelowo; provider-
status step + identical-except-operation-ID pair — Iman Schrock;
two-factor lookup check and the H2/R2 separation — Festus Jejelowo;
H2 decision question — Iman Schrock; binding machinery — EMILIA -09
section 7 (prior art); module design — Arjun Garg, Agorail Labs.
"""

import hashlib
import json
from decimal import Decimal

ESTABLISHED = "ESTABLISHED"
NOT_ESTABLISHED = "NOT_ESTABLISHED"
INDETERMINATE = "INDETERMINATE"
UNRESOLVED = "UNRESOLVED"
CONFLICT = "CONFLICT"

# Supported final outcome values in this model (frozen, Part C4).
FINAL_OUTCOMES = {"settled", "failed"}


class _ProviderUnavailable:
    """Sentinel for an explicit provider-unavailable status (P7).

    Distinct from None (absence of evidence, P5): the two leave the
    payment UNRESOLVED for different recorded reasons and must not
    share an input representation (frozen, Part C5)."""

    def __repr__(self):
        return "PROVIDER_UNAVAILABLE"


PROVIDER_UNAVAILABLE = _ProviderUnavailable()


def canonical_digest(obj):
    """SHA-256 of canonical (sorted-key, compact) JSON — the published
    evaluation's revision-digest convention, reused for base receipts."""
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(blob).hexdigest()


# ---------------------------------------------------------------- payments

def make_payment(op_id, **shared):
    """A synthetic payment. A and B are built with identical `shared`
    fields and differ only in op_id (frozen setup, Part D)."""
    payment = dict(shared)
    payment["operation_id"] = op_id
    # The base receipt binds the payment's own operation identity, so
    # A's and B's base receipts — and therefore their digests — differ
    # even though every shared attribute is identical.
    payment["base_receipt"] = {
        "operation_id": op_id,
        "payee": shared["payee"],
        "amount": shared["amount"],
        "currency": shared["currency"],
        "grant": shared["grant_id"],
        "grant_revision": shared["grant_revision"],
    }
    payment["base_receipt_digest"] = canonical_digest(payment["base_receipt"])
    return payment


def outcome_evidence(payment, outcome="settled"):
    """Provider outcome evidence for `payment`. Per the revised freeze
    (Part C1) the evidence CARRIES the base receipt it reports on, so
    the verifier can recompute its digest; it also carries the digest
    as issued and an outcome field."""
    return {
        "operation_id": payment["operation_id"],
        "base_receipt": dict(payment["base_receipt"]),
        "base_receipt_digest": payment["base_receipt_digest"],
        "outcome": outcome,
    }


def check_outcome(payment, evidence):
    """Answer 'what is the outcome of THIS payment's operation?' from
    presented evidence, under the revised freeze.

    Returns both findings separately (Part A): the evidence finding
    (what this evidence establishes for the queried operation) and the
    payment finding (ESTABLISHED or UNRESOLVED), plus each binding
    factor, the binding finding, and the outcome finding, each with
    its own field.

    - evidence None                  -> absence (P5)
    - evidence PROVIDER_UNAVAILABLE  -> provider unavailable (P7)
    - F-ID fails                     -> evidence NOT_ESTABLISHED for
                                        this operation; payment UNRESOLVED
    - F-DG fails                     -> same, with the failed sub-check
                                        named (Part C2)
    - binding passes, outcome absent
      or not final                   -> evidence NOT_ESTABLISHED as an
                                        outcome (binding ESTABLISHED is
                                        still reported); payment UNRESOLVED
    - binding passes, outcome final  -> ESTABLISHED / ESTABLISHED
    """
    if evidence is None:
        return {"f_id": None, "f_dg": None, "binding": None,
                "outcome_value": None, "outcome_final": False,
                "evidence_finding": None, "payment_finding": UNRESOLVED,
                "reason": "no evidence presented (absence)"}
    if evidence is PROVIDER_UNAVAILABLE:
        return {"f_id": None, "f_dg": None, "binding": None,
                "outcome_value": None, "outcome_final": False,
                "evidence_finding": None, "payment_finding": UNRESOLVED,
                "reason": "provider unavailable (explicit status)"}

    # F-ID — a missing operation-ID field is recorded as missing, not
    # merely unequal (control N4).
    ev_op = evidence.get("operation_id")
    if ev_op is None:
        f_id, f_id_note = False, "operation identifier missing from evidence"
    else:
        f_id = ev_op == payment["operation_id"]
        f_id_note = ("operation identifier matches" if f_id
                     else "evidence binds a different operation identifier")

    # F-DG — recomputation from the PRESENTED receipt (Part C2).
    presented = evidence.get("base_receipt")
    if presented is None:
        f_dg = False
        f_dg_detail = {"carried_matches_recomputed": None,
                       "binds_queried_receipt": False}
        f_dg_note = "evidence does not carry the base receipt; recomputation impossible"
    else:
        recomputed_presented = canonical_digest(presented)
        sub_a = recomputed_presented == evidence.get("base_receipt_digest")
        sub_b = recomputed_presented == canonical_digest(payment["base_receipt"])
        f_dg = sub_a and sub_b
        f_dg_detail = {"carried_matches_recomputed": sub_a,
                       "binds_queried_receipt": sub_b}
        if f_dg:
            f_dg_note = "digest recomputes from the presented receipt and binds this operation's base receipt"
        elif not sub_a:
            f_dg_note = "recomputed digest does not match the digest carried in the evidence (receipt mutated or digest stale)"
        else:
            f_dg_note = "digest recomputes consistently but binds a different base receipt, not this operation's"

    binding = ESTABLISHED if (f_id and f_dg) else NOT_ESTABLISHED

    # Outcome validation (Part C3/C4): separate from binding.
    outcome_present = "outcome" in evidence and evidence["outcome"] is not None
    outcome_value = evidence.get("outcome")
    outcome_final = outcome_present and outcome_value in FINAL_OUTCOMES

    if binding != ESTABLISHED:
        reason = f_id_note if not f_id else f_dg_note
        evidence_finding = NOT_ESTABLISHED
    elif not outcome_present:
        reason = "binding established, but outcome absent — no outcome is established"
        evidence_finding = NOT_ESTABLISHED
    elif not outcome_final:
        reason = f"binding established, but outcome not final: {outcome_value!r} — no outcome is established"
        evidence_finding = NOT_ESTABLISHED
    else:
        reason = ("both binding factors match this operation and a final "
                  "outcome is present — the evidenced outcome of the "
                  "operation the evidence binds, under the carrying profile")
        evidence_finding = ESTABLISHED

    return {"f_id": f_id, "f_dg": f_dg, "f_dg_detail": f_dg_detail,
            "f_id_note": f_id_note, "f_dg_note": f_dg_note,
            "binding": binding,
            "outcome_value": outcome_value, "outcome_final": outcome_final,
            "evidence_finding": evidence_finding,
            "payment_finding": ESTABLISHED if evidence_finding == ESTABLISHED
                               else UNRESOLVED,
            "reason": reason}


def check_conflict(payment, evidences):
    """P8 / N6 / N7: multiple authoritative artifacts for one operation.
    Only artifacts whose evidence finding is ESTABLISHED (binding AND
    final outcome, per the corrected check_outcome) count. Two
    established artifacts with different final outcomes -> explicit
    CONFLICT; binding correctness does not resolve contradictory
    content."""
    ok = [e for e in evidences
          if check_outcome(payment, e)["evidence_finding"] == ESTABLISHED]
    outcomes = {e["outcome"] for e in ok}
    if len(outcomes) > 1:
        return {"finding": CONFLICT, "payment_finding": UNRESOLVED,
                "reason": "conflicting authoritative outcome evidence"}
    if ok:
        return {"finding": ESTABLISHED, "payment_finding": ESTABLISHED,
                "reason": "consistent establishing evidence"}
    return {"finding": UNRESOLVED, "payment_finding": UNRESOLVED,
            "reason": "no establishing evidence"}


def authorization_only_result(payment):
    """N8: authorization succeeded for the payment; no execution or
    outcome evidence exists. Authorization is not execution evidence
    and settlement is never inferred from it."""
    return {"evidence_finding": None, "payment_finding": UNRESOLVED,
            "reason": "authorization succeeded; no execution/outcome "
                      "evidence — execution outcome unknown"}


SHARED = {
    "principal": "synthetic-principal",
    "issuer": "https://issuer.example",
    "grant_id": "grant-7f3a",
    "grant_revision": "R1",
    "payee": "payee.example",
    "currency": "EUR",
    "amount": "50.00",
    "action": "pay",
}


# --------------------------------------------------------------------- H2

# FIXTURE ASSUMPTIONS reproducing the verified baseline outputs of the
# frozen baseline suite (EXPECTATIONS.md frozen at 5184211;
# implementation at ba205b5; 23/23 author-run; independently reported
# as rerun 23/23 by Iman Schrock, EVID-558). Labelled as fixture
# assumptions per the revised freeze Part F.1 — not a fresh derivation.
BASELINE_H2_FIXTURE = {
    "q_app_r1": ESTABLISHED,        # historical approval of R1
    "q_app_r2": NOT_ESTABLISHED,    # no approval evidence for R2
    "h2_eff": INDETERMINATE,        # current effect: indeterminate
                                    # from approval evidence alone
}

R1_TERMS = {"actions": ["pay", "read"], "pay_cap": "1000.00",
            "currency": "EUR"}
R2_TERMS = {"actions": ["read"], "pay_cap": "0.00", "currency": "EUR"}


def h2_evidence_limited():
    """The ORIGINAL H2 case, exactly as frozen at 5184211. Inputs: only
    REV_BOUND(R1) approval evidence; the record that terms narrowed
    R1->R2. No authoritative current-state input is available to this
    case — that absence is the case. Returns the baseline fixture
    verdicts (see BASELINE_H2_FIXTURE); it does not call, and is not
    called by, h2_r2_decision."""
    return dict(BASELINE_H2_FIXTURE)


def h2_r2_decision(current_grant_record, payment_request, iss, grant_id):
    """H2-R2 — a SEPARATE case (Iman's decision question; Festus's
    separation), corrected per the revised freeze Part F.2.

    Extra inputs H2 does not have: the issuer's authoritative current
    grant record, and the payment request (action + amount) under
    decision. The record must describe the SAME (iss, grant_id) and
    carry the issuer-current-record source marker; an unavailable,
    wrong-grant, wrong-issuer or non-authoritative record yields
    INDETERMINATE (cannot decide) — never a decision, never a crash.
    Two further cannot-decide gates, frozen in the currency/terms
    addendum, sit between the authority check and the action/amount
    evaluation: the record's current_terms must be present and usable
    (G2), and the request currency must be the terms currency (G1).
    Reads the shared BASELINE_H2_FIXTURE for the historical findings;
    does not call h2_evidence_limited."""
    base = {
        "identity": "Same",
        "historical_approval_r1": BASELINE_H2_FIXTURE["q_app_r1"],
        "approval_r2": BASELINE_H2_FIXTURE["q_app_r2"],
        "historical_signature_validity": "Preserved",
        "actual_execution": "Not inferred",
        # The separation, stated in the result itself:
        "h2_eff_without_current_record": BASELINE_H2_FIXTURE["h2_eff"],
    }
    if current_grant_record is None:
        return {**base, "current_payment_permission": None,
                "decision": INDETERMINATE,
                "decision_basis": "authoritative current-state record unavailable — cannot decide"}
    if (current_grant_record.get("iss") != iss
            or current_grant_record.get("grant_id") != grant_id):
        return {**base, "current_payment_permission": None,
                "decision": INDETERMINATE,
                "decision_basis": "record does not describe this (iss, grant) — cannot decide this grant's payment"}
    if current_grant_record.get("source") != "issuer-current-record":
        return {**base, "current_payment_permission": None,
                "decision": INDETERMINATE,
                "decision_basis": "record is not marked as the issuer's current grant record — not authoritative for this decision"}

    # G2 — terms usability (frozen addendum, Part G2): current_terms
    # must be present and carry the fields the decision reads.
    terms = current_grant_record.get("current_terms")
    if (not isinstance(terms, dict)
            or not all(k in terms for k in ("actions", "pay_cap", "currency"))):
        return {**base, "current_payment_permission": None,
                "decision": INDETERMINATE,
                "decision_basis": "authoritative record carries no usable current_terms — cannot decide"}

    # G1 — currency comparability (frozen addendum, Part G1): the cap
    # is denominated in the terms currency and no conversion is
    # defined, so a request in another currency (or none) cannot be
    # decided against these terms. Precedes the action/amount checks.
    req_currency = payment_request.get("currency")
    if req_currency is None:
        return {**base, "current_payment_permission": None,
                "decision": INDETERMINATE,
                "decision_basis": "payment request carries no currency — comparability with the terms currency cannot be established"}
    if req_currency != terms["currency"]:
        return {**base, "current_payment_permission": None,
                "decision": INDETERMINATE,
                "decision_basis": f"request currency {req_currency} differs from the terms currency {terms['currency']} — the cap is denominated in the terms currency and no conversion is defined; cannot decide"}

    action_ok = payment_request["action"] in terms["actions"]
    amount_ok = (Decimal(str(payment_request["amount"]))
                 <= Decimal(str(terms["pay_cap"])))
    if not action_ok:
        permission, decision, basis = (
            "Absent", "Denied",
            "requested action absent from the current revision's terms")
    elif not amount_ok:
        permission, decision, basis = (
            "Present for the action; amount above the current cap",
            "Denied",
            "requested amount exceeds the current revision's cap")
    else:
        permission, decision, basis = (
            "Present", "Authorized",
            "requested action and amount are within the current revision's terms")
    return {**base, "current_payment_permission": permission,
            "decision": decision, "decision_basis": basis}


if __name__ == "__main__":
    raise SystemExit(
        "Library module — run run_payment_tests.py for the frozen case suite.")
