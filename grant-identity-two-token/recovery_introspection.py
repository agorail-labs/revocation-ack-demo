"""Recovery introspection group.

Implements EXPECTATIONS-ADDENDUM-RECOVERY-INTROSPECTION-2026-12-24.md.
Models existing-token status across a restore of earlier persisted
state: a fresh read returns ACTIVE, INACTIVE, or UNESTABLISHED.
UNESTABLISHED is based on state whose currency is not established; it
is neither evidence of current authority nor proof that a particular
revocation was enforced.
"""
from __future__ import annotations

ACTIVE, INACTIVE, UNESTABLISHED = "ACTIVE", "INACTIVE", "UNESTABLISHED"


class TokenBook:
    def __init__(self):
        # token -> {"parent": pair, "stored_active": bool,
        #           "revoked_established": bool, "evidence": str}
        self.tokens = {}
        self.revoked_parents = set()
        self.minted = 0

    def issue(self, token, parent):
        self.tokens[token] = {"parent": parent, "stored_active": True,
                              "revoked_established": False,
                              "evidence": "ESTABLISHED"}
        self.minted += 1

    def process_revocation(self, parent):
        self.revoked_parents.add(parent)
        for t in self.tokens.values():
            if t["parent"] == parent:
                t["stored_active"] = False
                t["revoked_established"] = True

    def snapshot(self):
        return {"tokens": {k: dict(v) for k, v in self.tokens.items()},
                "revoked_parents": set(self.revoked_parents)}

    def restore(self, snap, established):
        self.tokens = {k: dict(v) for k, v in snap["tokens"].items()}
        self.revoked_parents = set(snap["revoked_parents"])
        if not established:
            for t in self.tokens.values():
                t["evidence"] = "UNESTABLISHED"

    def reconcile_parent(self, parent, revoked):
        """Authoritative input bound to one pair."""
        if revoked:
            self.revoked_parents.add(parent)
            for t in self.tokens.values():
                if t["parent"] == parent:
                    t["evidence"] = "ESTABLISHED"
                    t["stored_active"] = False
                    t["revoked_established"] = True
        else:
            # confirms the parent currently unrevoked; a token revoked
            # under an established revocation is NOT revived by this
            for t in self.tokens.values():
                if t["parent"] == parent and not t["revoked_established"]:
                    t["evidence"] = "ESTABLISHED"

    def introspect(self, token, mutant=False):
        t = self.tokens[token]
        if mutant:
            return ACTIVE if t["stored_active"] else INACTIVE
        if t["revoked_established"] and t["parent"] in self.revoked_parents \
                and t["evidence"] == "ESTABLISHED":
            return INACTIVE
        if t["evidence"] != "ESTABLISHED":
            return UNESTABLISHED
        return ACTIVE if t["stored_active"] else INACTIVE


def run():
    results = []
    def check(name, got, want):
        results.append((name, got == want, f"got {got}, want {want}"))

    A, C = "https://a.example", "https://c.example"
    P, Q, CP = (A, "P"), (A, "Q"), (C, "P")

    b = TokenBook(); b.issue("T1", P); b.issue("T2", Q)
    check("RI-1 T1 active before revocation", b.introspect("T1"), ACTIVE)
    check("RI-1 T2 active before revocation", b.introspect("T2"), ACTIVE)
    s_old = b.snapshot()                      # snapshot predates the revocation
    b.process_revocation(P)
    check("RI-2 T1 inactive after revocation", b.introspect("T1"), INACTIVE)
    check("RI-2 T2 active after revocation", b.introspect("T2"), ACTIVE)

    b.restore(s_old, established=False)
    check("RI-3 T1 unestablished after uncertain restore", b.introspect("T1"), UNESTABLISHED)
    check("RI-M stored-flag mutant returns ACTIVE (fails RI-3 by design)",
          b.introspect("T1", mutant=True), ACTIVE)
    check("RI-6 T2 also unestablished in the same restore", b.introspect("T2"), UNESTABLISHED)
    b.reconcile_parent(CP, revoked=True)      # wrong pair: no effect on T1
    check("RI-4 wrong-pair reconciliation does not clear T1", b.introspect("T1"), UNESTABLISHED)
    minted_before = b.minted
    b.reconcile_parent(P, revoked=True)
    check("RI-5 T1 inactive after same-pair reconciliation", b.introspect("T1"), INACTIVE)
    check("RI-5 reconciliation mints no tokens", b.minted, minted_before)

    b2 = TokenBook(); b2.issue("T1", P)
    check("RI-7 healthy control active", b2.introspect("T1"), ACTIVE)
    b2.process_revocation(P)
    b2.reconcile_parent(P, revoked=False)     # parent now unrevoked upstream
    check("RI-7 unrevoked-parent reconciliation does not revive a revoked token",
          b2.introspect("T1"), INACTIVE)

    failed = [x for x in results if not x[1]]
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" ({detail})"))
    print(f"recovery-introspection group: {len(results) - len(failed)}/{len(results)} frozen expectations met")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run())
