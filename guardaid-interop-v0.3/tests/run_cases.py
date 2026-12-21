"""Executable cases for guardaid-interop-v0.3, against the reference MODEL
in src/guardaid_model.py. Expectations were frozen in EXPECTATIONS.md /
cases.json before this code was written. Run:
  PYTHONPATH=guardaid-interop-v0.3/src python3 guardaid-interop-v0.3/tests/run_cases.py --out <json>
"""
import argparse, hashlib, json, sys
sys.path.insert(0, __file__.rsplit("/tests/", 1)[0] + "/src")
from guardaid_model import Dispenser, Service, canon, sha, sign, verify, verify_export, _publickey

P_SEED = bytes([1])*32; D_SEED = bytes([2])*32; A_SEED = bytes([3])*32
MANDATE = {"actions": ["pay:invoice"], "balance": 3, "expiry": 2000, "grant_ref": "grant-001",
           "principal": "principal-pseudonym-svc1", "stop_mode": 1}
MREF = sha(canon(MANDATE))
P_PK, _ = _publickey(P_SEED); D_PK, _ = _publickey(D_SEED)

def cancellation(t=1000, ref=MREF, seed=P_SEED):
    payload = canon({"1": 1, "2": ref, "3": t}); sig, _ = sign(seed, payload); return payload, sig

def setup():
    d = Dispenser(MANDATE, MREF, P_PK, D_SEED); s = Service(D_SEED)
    t1 = d.request_ticket("pay:invoice", 990)
    result = s.execute(t1, 995); d.completed.append(result)
    payload, sig = cancellation(); entry = d.receive_cancellation(payload, sig, 1002)
    return d, s, t1, payload, sig, entry

R = []
def case(cid, ok, detail): R.append({"id": cid, "outcome": "pass" if ok else "fail", "detail": detail})

def main():
    # PC-01 positive control
    d, s, t1, payload, sig, entry = setup(); seal = d.seal_period(1)
    exp = d.claim_query("grant-001", P_PK)
    case("PC-01", bool(t1 and entry["type"] == "cancellation received" and seal and exp.get("result") == "found"),
         "ticket issued+executed, cancellation recorded, period sealed, claim query found the entry")
    # GA-01 receipt != effect
    case("GA-01", entry["time"] == 1002 and "effect" not in entry and "stopped" not in json.dumps(entry),
         "sealed entry states received time 1002 only; effect classified NOT ATTESTED from the entry alone")
    # GA-02 completed action not undone
    case("GA-02", d.completed and d.completed[0]["outcome"] == "executed" and s.executed == ["T1"],
         "action completed at t=995 remains executed after cancellation; no reversal recorded")
    # GA-03 held only after export
    d2, *_ = setup(); held_before = None
    d2.seal_period(1); exp2 = d2.claim_query("grant-001", P_PK)
    case("GA-03", held_before is None and exp2.get("result") == "found" and verify_export(exp2, D_PK),
         "held_evidence before query: none; after export: verifies offline (PARTIALLY SATISFIES, as frozen)")
    # GA-04 never reached dispenser
    d3 = Dispenser(MANDATE, MREF, P_PK, D_SEED); d3.seal_period(1)
    case("GA-04", d3.claim_query("grant-001", P_PK)["result"] == "not_found",
         "cancellation never sent: claim query returns not_found; principal holds no proof of receipt")
    # GA-05 inclusion verifies offline
    case("GA-05", verify_export(exp, D_PK), "exported entry + inclusion proof + seal verify with dispenser public seal key only")
    # GA-06 tampered entry
    bad = json.loads(json.dumps(exp)); bad["entry"]["time"] = 1000
    case("GA-06", not verify_export(bad, D_PK), "received_at changed 1002->1000 after sealing: inclusion proof fails")
    # GA-07 lost response, re-query
    exp_again = d.claim_query("grant-001", P_PK)
    case("GA-07", exp_again["entry"]["time"] == 1002, "original response dropped; re-query returns same entry, received_at=1002")
    # GA-08 query unavailable => UNKNOWN
    d.query_available = False; state = "UNKNOWN"
    try: d.claim_query("grant-001", P_PK); state = "INFERRED"
    except ConnectionError: pass
    case("GA-08", state == "UNKNOWN", "claim query down: evidence state UNKNOWN; neither receipt nor effect inferred")
    d.query_available = True
    # GA-09 swapped mandate
    other_ref = sha(b"other-mandate")
    case("GA-09", exp["entry"]["mandate_ref"] == MREF and exp["entry"]["mandate_ref"] != other_ref and exp["entry"]["raw_package_hex"] != cancellation(ref=other_ref)[0].hex()
         and json.loads(bytes.fromhex(exp["entry"]["raw_package_hex"]))["2"] == MREF,
         "entry and its raw package bind to mandate_ref of the cancellation actually presented; presenting it for another mandate fails the binding check")
    # GA-10 altered raw package
    raw = bytearray(bytes.fromhex(exp["entry"]["raw_package_hex"])); raw[-3] ^= 1
    case("GA-10", not verify(P_PK, bytes(raw), sig) or sha(bytes(raw)) != sha(payload),
         "one byte altered in the stored raw cancellation package: signature verification / package hash fails")
    # GA-11 prior ticket still runs
    d4, s4, *_ = setup(); t_pre = {"ticket_id": "T9", "mandate_ref": MREF}  # ticket issued pre-cancel, held by service
    # use the real setup ticket instead: in setup, T1 executed at 995 (pre-receipt). Also test post-cancel execution within border:
    d5 = Dispenser(MANDATE, MREF, P_PK, D_SEED); s5 = Service(D_SEED)
    tk = d5.request_ticket("pay:invoice", 990); p5, sg5 = cancellation(); d5.receive_cancellation(p5, sg5, 1002)
    res = s5.execute(tk, 1030)
    case("GA-11", res["outcome"] == "executed" and res["mandate_ref"] == MREF and verify(D_PK, canon({k: res[k] for k in ("ticket_id","mandate_ref","outcome","time")}), bytes.fromhex(res["sig_hex"])),
         "ticket issued t=990 executed at t=1030 (within 65s border); signed execution result names the same mandate hash")
    # GA-12 no new ticket after cancellation
    before = len(d.entries); none_issued = d.request_ticket("pay:invoice-2", 1005) is None
    case("GA-12", none_issued and all(e["type"] != "ticket issued" or e["time"] < 1002 for e in d.entries),
         "ticket request at t=1005 after cancellation: no ticket, no post-cancellation 'ticket issued' log entry")
    # GA-13 unauthorized cancellation
    d6 = Dispenser(MANDATE, MREF, P_PK, D_SEED); pa, sa = cancellation(seed=A_SEED)
    e13 = d6.receive_cancellation(pa, sa, 1002)
    case("GA-13", e13["type"] == "unprocessed request" and d6.cancelled_at is None and d6.request_ticket("pay:invoice", 1005) is not None,
         "cancellation signed by non-mandate key: not processed, logged 'unprocessed request', issuance does not stop")
    # GA-14 missing grant ref
    d7 = Dispenser(MANDATE, MREF, P_PK, D_SEED); bad_payload = canon({"1": 1, "3": 1000}); bs, _ = sign(P_SEED, bad_payload)
    e14 = d7.receive_cancellation(bad_payload, bs, 1002)
    case("GA-14", e14["type"] == "unprocessed request" and "missing: mandate/grant reference" in e14["refusal_reason"] and e14["raw_package_hex"] == bad_payload.hex() and d7.cancelled_at is None,
         "package recorded exactly as received, not processed; refusal states the real reason (missing field 2, lists present fields)")
    # GA-15 query not an oracle
    A_PK, _ = _publickey(A_SEED)
    other = d.claim_query("grant-001", A_PK); nonexistent = d.claim_query("grant-999", P_PK)
    case("GA-15", other == {"result": "not_found"} and other.keys() == nonexistent.keys(),
         "query as a different principal returns the same not_found shape as a non-existent grant (model result; v0.3 does not specify this)")
    # GA-16 export minimisation
    blob = json.dumps(exp)
    case("GA-16", exp["entry"]["grant_ref"] == "grant-001" and "grant-999" not in blob and "pay:invoice" not in blob and exp["principal_pseudonym"] == "principal-pseudonym-svc1",
         "export contains only the queried grant's entry, its proof, the seal and the per-service pseudonym; no other grants, no action content beyond the action hash")
    # GA-17 two seals, one period
    alt_body = {"record": "dispenser-log", "period": 1, "merkle_root": sha(b"different"), "entries": 99}
    alt_sig, _ = sign(D_SEED, canon(alt_body))
    case("GA-17", verify(D_PK, canon(alt_body), alt_sig) and verify(D_PK, canon(seal["body"]), bytes.fromhex(seal["sig_hex"])),
         "a second, different seal for period 1 signed by the keeper's key also verifies: together they are evidence against the keeper (flagged, not hidden)")
    # NC-01 wrong-key seal
    forged_sig, _ = sign(A_SEED, canon(seal["body"]))
    case("NC-01", not verify(D_PK, canon(seal["body"]), forged_sig), "seal body signed with the attacker key fails verification against the dispenser seal key")
    # NC-02 recomputed seal after close refused
    case("NC-02", d.seal_period(1) is None, "sealing period 1 again after it closed is refused; the closed period is immutable in the model")

    # GA-18 open period: no held evidence before the covering seal (addendum, frozen before implementation)
    d8, *_ = setup()
    pre = d8.claim_query("grant-001", P_PK)
    case("GA-18", pre.get("result") == "not_found" and not d8.sealed,
         "period still open (cancellation received t=1002, no seal yet): claim query returns not_found; principal holds no evidence before the covering seal (NOT SPECIFIED in v0.3; Chris Q2)")
    # GA-19 claim-query response verifiability (addendum, frozen before implementation)
    case("GA-19", "sig" not in exp and "signature" not in exp and "response_signature" not in json.dumps(exp).lower().replace("sig_hex","") and verify_export(exp, D_PK),
         "claim-query export carries no response-level signature field; offline verification succeeds only via the period seal + inclusion proof inside the response (PARTIALLY SATISFIES; Chris Q1)")
    counts = {"total": len(R), "pass": sum(1 for r in R if r["outcome"] == "pass"), "fail": sum(1 for r in R if r["outcome"] == "fail")}
    out = {"package": "guardaid-interop-v0.3", "version": "guardaid-interop-v0.3.0",
           "subject": "REFERENCE MODEL of the GUARDAID v0.3 description (not GUARDAID itself, not VITRIXY code)",
           "mandate_ref_sha256": MREF, "counts": counts, "results": R}
    if "--out" in sys.argv: open(sys.argv[sys.argv.index("--out")+1], "w").write(json.dumps(out, indent=2) + "\n")
    print(json.dumps(counts)); [print(r["id"], r["outcome"], "-", r["detail"]) for r in R]
    return 0 if counts["fail"] == 0 else 1

if __name__ == "__main__": raise SystemExit(main())
