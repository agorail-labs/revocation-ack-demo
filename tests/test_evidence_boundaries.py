"""Synthetic evidence-boundary checks; not implementation/conformance results.

The model assumes any authenticated observation has been checked by an
independent verifier against the relevant trust policy. It does not
implement signing or establish the truth of observations outside the model.
"""
import json
import unittest
from pathlib import Path

VECTORS = Path(__file__).resolve().parents[1] / "vectors" / "interop-synthetic" / "revocation-ack-interop-synthetic.json"


def runtime_decision(policy, fault):
    return "deny" if fault else policy


def verify_fault_explanation(record, observation):
    if record["verdict"] != "deny":
        return "not-applicable"
    if observation is None:
        return "unknown"
    if (observation["verified_and_authorized"] and
        observation["decision_id"] == record["decision_id"] and
        observation["state_ref"] == record["state_ref"] and
        observation["fault"]):
        return "established-under-assumed-trust"
    return "unknown"


def effects(revocation_dedup, execution_dedup):
    """Count the two independent effects for repeated inputs in a model."""
    revoked = set()
    charged = set()
    revocation_effects = charge_effects = 0
    for target in ("grant-A", "grant-A"):
        if not revocation_dedup or target not in revoked:
            revocation_effects += 1
            revoked.add(target)
    for charge in ("charge-A", "charge-A"):
        if not execution_dedup or charge not in charged:
            charge_effects += 1
            charged.add(charge)
    return revocation_effects, charge_effects


def derive_link(pre, post, evidence):
    if evidence is None or not evidence["verified_and_authorized"]:
        return "unknown"
    if (evidence["authority"] == pre["authority"] == post["authority"] and
        evidence["from"] == pre["ref"] and evidence["to"] == post["ref"]):
        return "established-under-assumed-trust"
    return "unknown"


class EvidenceBoundaries(unittest.TestCase):
    def test_matched_runtime_outcomes_and_retained_evidence(self):
        cases = json.loads(VECTORS.read_text())["cases"]
        case = next(c for c in cases if c["id"].startswith("IA-T7"))
        for item in case["executor_scope_addendum"]["matched_cases"]:
            with self.subTest(item=item["id"]):
                record = {"decision_id": "D1", "state_ref": "S1",
                          "verdict": runtime_decision(item["retained_policy"],
                                                      item["runtime_fault"])}
                observation = ({"verified_and_authorized": True,
                                "decision_id": "D1", "state_ref": "S1", "fault": True}
                               if item["retained_fault_evidence"] == "authenticated-and-bound"
                               else None)
                self.assertEqual(record["verdict"], item["runtime_decision"])
                self.assertEqual(item["retained_policy"], item["offline_policy"])
                self.assertEqual(verify_fault_explanation(record, observation),
                                 item["verified_explanation"])

    def test_wrong_or_untrusted_fault_claims_do_not_establish_reason(self):
        record = {"decision_id": "D1", "state_ref": "S1", "verdict": "deny"}
        observation = {"verified_and_authorized": True, "decision_id": "D1",
                       "state_ref": "S1", "fault": True}
        for field, replacement in (("verified_and_authorized", False),
                                   ("decision_id", "D2"), ("state_ref", "S2"),
                                   ("fault", False)):
            with self.subTest(field=field):
                self.assertEqual(verify_fault_explanation(
                    record, {**observation, field: replacement}), "unknown")

    def test_absent_runtime_fault_evidence_cannot_turn_deny_into_allow(self):
        record = {"decision_id": "D1", "state_ref": "S1",
                  "verdict": runtime_decision("allow", True)}
        self.assertEqual(verify_fault_explanation(record, None), "unknown")
        self.assertEqual(record["verdict"], "deny")

    def test_revocation_and_execution_replay_are_independent(self):
        self.assertEqual(effects(True, True), (1, 1))
        self.assertEqual(effects(False, True), (2, 1))
        self.assertEqual(effects(True, False), (1, 2))
        self.assertEqual(effects(False, False), (2, 2))

    def test_equal_terms_and_key_are_not_mandate_identity(self):
        a = {"authority": "M1", "terms": "terms-shared", "key": "K1"}
        b = {**a, "authority": "M2"}
        self.assertEqual((a["terms"], a["key"]), (b["terms"], b["key"]))
        self.assertNotEqual(a["authority"], b["authority"])

    def test_linkage_needs_ordered_authenticated_evidence(self):
        pre = {"authority": "M1", "ref": "S1"}
        post = {"authority": "M1", "ref": "S2"}
        evidence = {"verified_and_authorized": True, "authority": "M1",
                    "from": "S1", "to": "S2"}
        self.assertEqual(derive_link(pre, post, evidence),
                         "established-under-assumed-trust")
        self.assertEqual(derive_link(pre, post, None), "unknown")
        for change in ({"verified_and_authorized": False},
                       {"authority": "M2"}, {"from": "S2", "to": "S1"}):
            self.assertEqual(derive_link(pre, post, {**evidence, **change}),
                             "unknown")
        self.assertEqual(derive_link(pre, {**post, "authority": "M2"}, evidence),
                         "unknown")

    def test_template_lists_all_eight_cases(self):
        template = (VECTORS.parent / "RUN-REPORT-TEMPLATE.md").read_text()
        self.assertIn("cases IA-T1 … IA-T8", template)
        self.assertIn("outcomes recorded: _ of 8", template)
        for number in range(1, 9):
            self.assertIn(f"| IA-T{number} ", template)


if __name__ == "__main__":
    unittest.main()
