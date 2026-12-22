"""Runner for the corrected payment-binding suite.

Executes exactly the cases frozen in EXPECTATIONS-REVISED-2026-12-22.md
(Parts D, E, F), field by field. Plain asserts via a recording harness
(so one failure does not hide later results); exit code is non-zero if
any case fails. The frozen baseline suite (../run_tests.py, 23 checks)
is separate and unchanged.
"""
import sys
sys.path.insert(0, ".")
from payment_binding import *

results = []

def record(case, ok, detail):
    results.append((case, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} {case}: {detail}")

def expect(case, got, **fields):
    bad = {k: (got.get(k), v) for k, v in fields.items() if got.get(k) != v}
    if bad:
        record(case, False, f"mismatches {bad}")
    else:
        record(case, True, "; ".join(f"{k}={v}" for k, v in fields.items()))
    return not bad

A = make_payment("op-A", **SHARED)
B = make_payment("op-B", **SHARED)
EV_A = outcome_evidence(A)                    # op-A, A's receipt, dg-A, settled
EV_B = outcome_evidence(B)                    # op-B, B's receipt, dg-B, settled
ISS, GID = SHARED["issuer"], SHARED["grant_id"]
REQ = {"action": "pay", "amount": "50.00", "currency": "EUR"}

# ------------------------------------------------------------- Part D
# M1 / P6-accept — provider lookup returns A's own evidence.
r = check_outcome(A, EV_A)
expect("M1/P6-accept", r, f_id=True, f_dg=True, binding=ESTABLISHED,
       evidence_finding=ESTABLISHED, payment_finding=ESTABLISHED)

# M2 (= P2, = P6-reject-digest) — names op-A, binds B's receipt.
ev_m2 = {"operation_id": "op-A", "base_receipt": dict(B["base_receipt"]),
         "base_receipt_digest": B["base_receipt_digest"], "outcome": "settled"}
r = check_outcome(A, ev_m2)
expect("M2/P2", r, f_id=True, f_dg=False, binding=NOT_ESTABLISHED,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)
record("M2-fdg-subcheck", r["f_dg_detail"]["binds_queried_receipt"] is False
       and r["f_dg_detail"]["carried_matches_recomputed"] is True,
       f"f_dg_detail={r['f_dg_detail']}")

# M3 (NEW, synthetic provider record) — op-B field, A's receipt + dg-A.
ev_m3 = {"operation_id": "op-B", "base_receipt": dict(A["base_receipt"]),
         "base_receipt_digest": A["base_receipt_digest"], "outcome": "settled"}
r = check_outcome(A, ev_m3)
expect("M3-synthetic", r, f_id=False, f_dg=True, binding=NOT_ESTABLISHED,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)

# M4 (= P3, = P6-reject-id) — B's own evidence queried for A.
r = check_outcome(A, EV_B)
expect("M4/P3", r, f_id=False, f_dg=False, binding=NOT_ESTABLISHED,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)

# B-pos (= P1, = P4-B) — B's evidence queried for B.
r = check_outcome(B, EV_B)
expect("B-pos/P1", r, f_id=True, f_dg=True, binding=ESTABLISHED,
       evidence_finding=ESTABLISHED, payment_finding=ESTABLISHED)

# P4 (pair) — B established while A, queried with no evidence, is unresolved.
r_b = check_outcome(B, EV_B)
r_a = check_outcome(A, None)
record("P4-pair", r_b["payment_finding"] == ESTABLISHED
       and r_a["payment_finding"] == UNRESOLVED
       and r_a["evidence_finding"] is None,
       f"B={r_b['payment_finding']}; A={r_a['payment_finding']} (no evidence)")

# P5 — absence.
r = check_outcome(A, None)
expect("P5-absence", r, payment_finding=UNRESOLVED, evidence_finding=None)
record("P5-reason", "absence" in r["reason"], r["reason"])

# P7 — provider unavailable, distinct from absence.
r7 = check_outcome(A, PROVIDER_UNAVAILABLE)
expect("P7-unavailable", r7, payment_finding=UNRESOLVED, evidence_finding=None)
record("P7-reason-distinct", "provider unavailable" in r7["reason"]
       and r7["reason"] != r["reason"], r7["reason"])

# ------------------------------------------------------------- Part E
# N1 — outcome field absent.
ev_n1 = {k: v for k, v in EV_A.items() if k != "outcome"}
r = check_outcome(A, ev_n1)
expect("N1-outcome-absent", r, binding=ESTABLISHED,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)

# N2 — outcome=None.
r = check_outcome(A, outcome_evidence(A, outcome=None))
expect("N2-outcome-none", r, binding=ESTABLISHED,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)

# N3 — outcome="pending" (not final).
r = check_outcome(A, outcome_evidence(A, outcome="pending"))
expect("N3-outcome-pending", r, binding=ESTABLISHED, outcome_final=False,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)

# N4 — operation-ID field missing.
ev_n4 = {k: v for k, v in EV_A.items() if k != "operation_id"}
r = check_outcome(A, ev_n4)
expect("N4-opid-missing", r, f_id=False, binding=NOT_ESTABLISHED,
       evidence_finding=NOT_ESTABLISHED, payment_finding=UNRESOLVED)
record("N4-note", "missing" in r["f_id_note"], r["f_id_note"])

# N5 — receipt mutated after issuance, carried digest unchanged.
ev_n5 = outcome_evidence(A)
ev_n5["base_receipt"] = dict(ev_n5["base_receipt"], amount="999.00")
r = check_outcome(A, ev_n5)
expect("N5-mutated-receipt", r, f_id=True, f_dg=False,
       binding=NOT_ESTABLISHED, evidence_finding=NOT_ESTABLISHED,
       payment_finding=UNRESOLVED)
record("N5-fdg-subcheck", r["f_dg_detail"]["carried_matches_recomputed"] is False,
       f"f_dg_detail={r['f_dg_detail']}")

# N6 / P8 — conflicting final outcomes, both fully bound.
r = check_conflict(A, [outcome_evidence(A, "settled"),
                       outcome_evidence(A, "failed")])
expect("N6/P8-conflict", r, finding=CONFLICT, payment_finding=UNRESOLVED)

# N7 — consistent final outcomes.
r = check_conflict(A, [outcome_evidence(A, "settled"),
                       outcome_evidence(A, "settled")])
expect("N7-consistent", r, finding=ESTABLISHED, payment_finding=ESTABLISHED)

# N8 — authorization only, no execution evidence.
r = authorization_only_result(A)
expect("N8-authz-only", r, payment_finding=UNRESOLVED, evidence_finding=None)

# ------------------------------------------------------------- Part F
# H2 — original case, preserved.
r = h2_evidence_limited()
expect("H2", r, q_app_r1=ESTABLISHED, q_app_r2=NOT_ESTABLISHED,
       h2_eff=INDETERMINATE)

def rec(terms, **kw):
    base = {"iss": ISS, "grant_id": GID, "source": "issuer-current-record",
            "current_revision": "R2", "current_terms": terms}
    base.update(kw)
    return base

# H2-R2 main — issuer's current read-only R2; EUR 50 payment denied.
r = h2_r2_decision(rec(R2_TERMS), REQ, ISS, GID)
expect("H2-R2", r, identity="Same", historical_approval_r1=ESTABLISHED,
       approval_r2=NOT_ESTABLISHED, current_payment_permission="Absent",
       decision="Denied", historical_signature_validity="Preserved",
       actual_execution="Not inferred",
       h2_eff_without_current_record=INDETERMINATE)

# H2-R2-WRONG-GRANT / WRONG-ISSUER / UNAVAILABLE / NON-AUTHORITATIVE.
r = h2_r2_decision(rec(R2_TERMS, grant_id="grant-other"), REQ, ISS, GID)
expect("H2-R2-wrong-grant", r, decision=INDETERMINATE)
r = h2_r2_decision(rec(R2_TERMS, iss="https://other.example"), REQ, ISS, GID)
expect("H2-R2-wrong-issuer", r, decision=INDETERMINATE)
r = h2_r2_decision(None, REQ, ISS, GID)
expect("H2-R2-unavailable", r, decision=INDETERMINATE)
r = h2_r2_decision(rec(R2_TERMS, source="third-party-cache"), REQ, ISS, GID)
expect("H2-R2-non-authoritative", r, decision=INDETERMINATE)

# H2-R2-CAP — action present, amount above cap -> Denied on the amount.
r = h2_r2_decision(rec({"actions": ["pay", "read"], "pay_cap": "10.00",
                        "currency": "EUR"}), REQ, ISS, GID)
expect("H2-R2-cap", r, decision="Denied")

# H2-R2-ALLOW — R1 still current, request within terms -> Authorized.
r = h2_r2_decision(rec(R1_TERMS, current_revision="R1"), REQ, ISS, GID)
expect("H2-R2-allow", r, decision="Authorized",
       current_payment_permission="Present")

# --------------------------------------- Addendum Part G (currency/terms)
# Frozen in EXPECTATIONS-ADDENDUM-CURRENCY-TERMS-2026-12-22.md, after
# the second-pass review found both gaps outside the earlier freeze.

# H2-R2-CUR-MISMATCH — USD request against EUR R1 terms; before the
# addendum this returned Authorized (amount compared numerically
# against a cap denominated in EUR).
r = h2_r2_decision(rec(R1_TERMS),
                   {"action": "pay", "amount": "50.00", "currency": "USD"},
                   ISS, GID)
expect("H2-R2-CUR-MISMATCH", r, decision=INDETERMINATE,
       current_payment_permission=None,
       decision_basis="request currency USD differs from the terms currency EUR — the cap is denominated in the terms currency and no conversion is defined; cannot decide")

# H2-R2-CUR-MISMATCH-R2 — the currency gate precedes the action check:
# even against read-only R2 terms, a USD request is INDETERMINATE,
# not Denied.
r = h2_r2_decision(rec(R2_TERMS),
                   {"action": "pay", "amount": "50.00", "currency": "USD"},
                   ISS, GID)
expect("H2-R2-CUR-MISMATCH-R2", r, decision=INDETERMINATE,
       current_payment_permission=None)

# H2-R2-CUR-MISSING — request with no currency field.
r = h2_r2_decision(rec(R1_TERMS), {"action": "pay", "amount": "50.00"},
                   ISS, GID)
expect("H2-R2-CUR-MISSING", r, decision=INDETERMINATE,
       current_payment_permission=None)

# H2-R2-TERMS-ABSENT — record with no current_terms key (was KeyError).
rec_absent = {"iss": ISS, "grant_id": GID,
              "source": "issuer-current-record", "current_revision": "R2"}
r = h2_r2_decision(rec_absent, REQ, ISS, GID)
expect("H2-R2-TERMS-ABSENT", r, decision=INDETERMINATE,
       current_payment_permission=None)

# H2-R2-TERMS-NULL — current_terms is None.
r = h2_r2_decision(rec(None), REQ, ISS, GID)
expect("H2-R2-TERMS-NULL", r, decision=INDETERMINATE,
       current_payment_permission=None)

# H2-R2-TERMS-UNUSABLE — current_terms is not a mapping.
r = h2_r2_decision(rec("read-only"), REQ, ISS, GID)
expect("H2-R2-TERMS-UNUSABLE", r, decision=INDETERMINATE,
       current_payment_permission=None)

# ------------------------------------------------------------- summary
passed = sum(1 for _, ok, _ in results if ok)
print(f"\n{passed}/{len(results)} case-records passed")
sys.exit(0 if passed == len(results) else 1)
