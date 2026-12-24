"""Recovery and early-revocation group.

Implements EXPECTATIONS-ADDENDUM-RECOVERY-2026-12-24.md (RC / EA / DR).
Snapshots simulate persisted state; reconciliation is a declared
trusted authority input bound to one (iss, grant-identifier) pair.
Decisions record (decision, reason, tokens minted, relied-on pair).
"""
from __future__ import annotations

REVOKED_PARENT = "REVOKED_PARENT"
UNKNOWN_PARENT = "UNKNOWN_PARENT"
EXPIRED = "EXPIRED"
DEFERRED_UNCERTAIN = "DEFERRED_UNCERTAIN"
PARENT_SET_INCOMPLETE = "PARENT_SET_INCOMPLETE"
ADMITTED = "ADMITTED"
REFUSED = "REFUSED"
DEFERRED = "DEFERRED"


class RB:
    def __init__(self, skew=300):
        self.skew = skew
        self.grants = {}            # L -> {"parents": set, "rule": str}
        self.revocations = set()    # pair-keyed, independent of grants
        self.uncertain = set()      # pairs whose restored state is unestablished
        self.counter = 0

    def add_grant(self, L, parents, rule="EITHER"):
        self.grants[L] = {"parents": set(parents), "rule": rule}

    def process_revocation(self, parent, authenticated=True):
        if authenticated:
            self.revocations.add(parent)

    def snapshot(self):
        return {"revocations": set(self.revocations), "counter": self.counter}

    def restore(self, snap, verified_current=True):
        self.revocations = set(snap["revocations"])
        self.counter = snap["counter"]
        if not verified_current:
            # currency/integrity of the restored state is not established
            # for any parent the pre-restore state knew about
            self.uncertain |= set(snap.get("known_parents", []))

    def reconcile(self, parent, revoked):
        """Authoritative input bound to exactly this pair."""
        self.uncertain.discard(parent)
        if revoked:
            self.revocations.add(parent)
        else:
            self.revocations.discard(parent)

    def _mint(self):
        self.counter += 1
        return self.counter

    def admit(self, L, parent, assertion_exp, now):
        """Returns (decision, reason, minted, relied_on_pair)."""
        g = self.grants.get(L)
        if g is None or parent not in g["parents"]:
            return (REFUSED, UNKNOWN_PARENT, 0, None)
        if parent in self.uncertain:
            return (DEFERRED, DEFERRED_UNCERTAIN, 0, parent)
        if now > assertion_exp + self.skew:
            return (REFUSED, EXPIRED, 0, None)
        if parent in self.revocations:
            return (REFUSED, REVOKED_PARENT, 0, parent)
        if g["rule"] == "BOTH":
            others = g["parents"] - {parent}
            if any(p in self.revocations or p in self.uncertain for p in others):
                return (REFUSED, PARENT_SET_INCOMPLETE, 0, None)
        self._mint()
        return (ADMITTED, ADMITTED, 1, parent)


def run():
    results = []
    def check(name, got, want):
        results.append((name, got == want, f"got {got}, want {want}"))

    A, C = "https://a.example", "https://c.example"
    P, Q, CP = (A, "P"), (A, "Q"), (C, "P")

    def world():
        b = RB()
        b.add_grant("L", [P, Q, CP])
        return b

    # ---- RC-1: verified-current recovery refuses on the record
    b = world(); b.process_revocation(P); snap = b.snapshot()
    b2 = world(); b2.restore(snap, verified_current=True)
    d = b2.admit("L", P, assertion_exp=5000, now=100)
    check("RC-1 recovered revocation refuses (A,P)", d, (REFUSED, REVOKED_PARENT, 0, P))
    d = b2.admit("L", Q, assertion_exp=5000, now=100)
    check("RC-1c (A,Q) control admitted, one token", d, (ADMITTED, ADMITTED, 1, Q))
    d = b2.admit("L", CP, assertion_exp=5000, now=100)
    check("RC-1c (C,P) control admitted, one token", d, (ADMITTED, ADMITTED, 1, CP))
    b3 = world(); s0 = b3.snapshot(); b3.restore(s0, verified_current=True)
    d = b3.admit("L", P, assertion_exp=5000, now=100)
    check("RC-1c healthy recovery admits, one token", d, (ADMITTED, ADMITTED, 1, P))

    # ---- RC-2: uncertain restored state defers; mutant admits
    b = world(); pre = b.snapshot(); pre["known_parents"] = [P, Q, CP]
    b.process_revocation(P)                      # revocation happens after the snapshot
    b.restore(pre, verified_current=False)       # restart from the earlier, uncertain state
    d = b.admit("L", P, assertion_exp=5000, now=100)
    check("RC-2 uncertain restore defers, zero tokens", d, (DEFERRED, DEFERRED_UNCERTAIN, 0, P))
    bm = world(); bm.restore(pre, verified_current=False)
    bm.uncertain.clear()                         # mutant: treats restored absence as permission
    d = bm.admit("L", P, assertion_exp=5000, now=100)
    check("RC-2m silent-permission mutant fails RC-2 (admits)", d[0], ADMITTED)

    # ---- RC-3: reconciliation resolves, bound to the pair
    b.reconcile(CP, revoked=True)                # wrong pair: must not resolve (A,P)
    d = b.admit("L", P, assertion_exp=5000, now=100)
    check("RC-3b reconciliation for (C,P) does not resolve (A,P)", d[1], DEFERRED_UNCERTAIN)
    d = b.admit("L", P, assertion_exp=5000, now=100)
    check("RC-3c still deferred; time alone changes nothing", d[1], DEFERRED_UNCERTAIN)
    b.reconcile(P, revoked=True)
    d = b.admit("L", P, assertion_exp=5000, now=100)
    check("RC-3 reconciliation confirms revocation; refused on that basis", d, (REFUSED, REVOKED_PARENT, 0, P))
    b4 = world(); pre4 = b4.snapshot(); pre4["known_parents"] = [P]
    b4.restore(pre4, verified_current=False)
    b4.reconcile(P, revoked=False)
    d = b4.admit("L", P, assertion_exp=5000, now=100)
    check("RC-3d reconciliation confirms unrevoked; admitted, one token", d, (ADMITTED, ADMITTED, 1, P))

    # ---- EA: revocation before any local relationship
    b = RB(); b.process_revocation(P, authenticated=True)   # no grants exist yet
    b.add_grant("L", [P, Q])
    d = b.admit("L", P, assertion_exp=5000, now=100)
    check("EA-1 first assertion refused on pre-relationship record", d, (REFUSED, REVOKED_PARENT, 0, P))
    d = b.admit("L", Q, assertion_exp=5000, now=100)
    check("EA-3 (A,Q) first assertion admitted", d[0], ADMITTED)
    b.add_grant("L2", [CP])
    d = b.admit("L2", CP, assertion_exp=5000, now=100)
    check("EA-3 (C,P) first assertion admitted", d[0], ADMITTED)
    b5 = RB(); b5.add_grant("L", [P, Q])
    d = b5.admit("L", P, assertion_exp=5000, now=100)
    check("EA-2 matched control: first assertion admitted", d, (ADMITTED, ADMITTED, 1, P))
    b6 = RB(); b6.process_revocation(P, authenticated=False)  # unbound event: not recorded
    b6.process_revocation((C, "P"), authenticated=True)       # different pair entirely
    b6.add_grant("L", [P, Q])
    d = b6.admit("L", P, assertion_exp=5000, now=100)
    check("EA-4 unauthenticated/unbound event is not a known revocation", d[0], ADMITTED)
    bm = RB()  # mutant: discards revocations with no matching local grant
    if bm.grants:
        bm.process_revocation(P, authenticated=True)
    bm.add_grant("L", [P, Q])
    d = bm.admit("L", P, assertion_exp=5000, now=100)
    check("EA-M discard-without-grant mutant fails EA-1 (admits)", d[0], ADMITTED)

    # ---- DR: dependency rule evaluated at admission
    b = RB(); b.add_grant("L", [P, Q], rule="BOTH"); b.process_revocation(P)
    d = b.admit("L", Q, assertion_exp=5000, now=100)
    check("DR-1 BOTH-required: issuance via Q not admitted while P revoked", d, (REFUSED, PARENT_SET_INCOMPLETE, 0, None))
    b = RB(); b.add_grant("L", [P, Q], rule="EITHER"); b.process_revocation(P)
    d = b.admit("L", Q, assertion_exp=5000, now=100)
    check("DR-2 EITHER with Q sufficient: admitted", d, (ADMITTED, ADMITTED, 1, Q))

    failed = [x for x in results if not x[1]]
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" ({detail})"))
    print(f"recovery group: {len(results) - len(failed)}/{len(results)} frozen expectations met")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run())
