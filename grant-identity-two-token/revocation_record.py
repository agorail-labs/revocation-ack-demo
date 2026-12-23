"""Revocation-record group: known-revocation record keyed by (iss, grant).

Implements the frozen expectations in
EXPECTATIONS-ADDENDUM-REVOCATION-RECORD-2026-12-23.md (NA / PP / US).
Synthetic model: signatures assumed; no live endpoint is queried.
"""
from __future__ import annotations

REVOKED_PARENT = "REVOKED_PARENT"
UNKNOWN_PARENT = "UNKNOWN_PARENT"
EXPIRED = "EXPIRED"
ADMITTED = "ADMITTED"


class B:
    def __init__(self, skew=300, record_mode="pair"):
        self.skew = skew
        self.record_mode = record_mode  # "pair" | "per-grant" (mutant)
        self.grants = {}          # L -> {"parents": set, "rule": str, "can_issue": set}
        self.tokens = {}          # tid -> {"grant": L, "parent": pair, "exp": int}
        self.known_revocations = set()        # pairs (pair mode)
        self.grant_revocations = {}           # L -> set of pairs (mutant mode)
        self.counter = 0

    def add_grant(self, L, parents, rule="EITHER", can_issue=()):
        self.grants[L] = {"parents": set(parents), "rule": rule,
                          "can_issue": set(can_issue)}

    def _mint(self, L, parent, exp):
        self.counter += 1
        tid = f"T{self.counter}"
        self.tokens[tid] = {"grant": L, "parent": parent, "exp": exp}
        return tid

    def _revoked(self, L, parent):
        if self.record_mode == "pair":
            return parent in self.known_revocations
        return parent in self.grant_revocations.get(L, set())

    def process_revocation(self, parent):
        if self.record_mode == "pair":
            self.known_revocations.add(parent)
        else:
            # Mutant: the record is kept with ONE local grant (the first
            # that lists the parent) and is cleared when that grant closes.
            for L, g in self.grants.items():
                if parent in g["parents"]:
                    self.grant_revocations.setdefault(L, set()).add(parent)
                    break

    def close_grant(self, L):
        del self.grants[L]
        self.grant_revocations.pop(L, None)  # pair mode: no such entry; record survives

    def live_tokens_from(self, parent, now):
        return [t for t, v in self.tokens.items()
                if v["parent"] == parent and v["exp"] > now]

    def issue_without_assertion(self, L, parent, now, exp=2000):
        g = self.grants.get(L)
        if g is None or parent not in g["parents"]:
            return (UNKNOWN_PARENT, None)
        if parent not in g["can_issue"]:
            return (UNKNOWN_PARENT, None)
        if self._revoked(L, parent):
            return (REVOKED_PARENT, None)
        return (ADMITTED, self._mint(L, parent, exp))

    def admit_assertion(self, L, parent, assertion_exp, now):
        g = self.grants.get(L)
        if g is None or parent not in g["parents"]:
            return UNKNOWN_PARENT
        if now > assertion_exp + self.skew:
            return EXPIRED  # outside the acceptance horizon: not evaluated further
        if self._revoked(L, parent):
            return REVOKED_PARENT
        self._mint(L, parent, 2000)
        return ADMITTED


def run():
    results = []
    def check(name, got, want):
        results.append((name, got == want, f"got {got}, want {want}"))

    A, C = "https://a.example", "https://c.example"
    P, Q = (A, "P"), (A, "Q")

    # ---- NA: no-assertion discriminator
    def na_world():
        b = B()
        b.add_grant("L", [P, Q], rule="EITHER", can_issue=[P, Q])
        b._mint("L", P, exp=500)          # the last P-derived token; expires by t=600
        return b
    b = na_world()
    r, tid = b.issue_without_assertion("L", P, now=100)
    check("NA-1 control admits issuance from P without assertion", r, ADMITTED)
    b = na_world()                        # reset world for the revocation path
    assert not b.live_tokens_from(P, now=600)
    b.process_revocation(P)
    r, tid = b.issue_without_assertion("L", P, now=600)
    check("NA-2 no-assertion issuance via revoked P refused", r, REVOKED_PARENT)
    check("NA-2 zero new tokens", tid, None)
    r, _ = b.issue_without_assertion("L", Q, now=600)
    check("NA-3 issuance via independently sufficient Q admitted", r, ADMITTED)
    b2 = B(); b2.add_grant("L", [P, Q], rule="BOTH", can_issue=[P, Q])
    b2.process_revocation(P)
    r, _ = b2.issue_without_assertion("L", P, now=600)
    check("NA-4 both-required does not admit via revoked P", r, REVOKED_PARENT)
    r, _ = b.issue_without_assertion("L", (A, "ZZZ"), now=600)
    check("NA-5 unknown parent is a distinct refusal", r, UNKNOWN_PARENT)

    # ---- PP: pair persistence across local grants
    def pp_world(mode="pair"):
        b = B(record_mode=mode)
        b.add_grant("L1", [P, Q], can_issue=[P, Q])
        b.add_grant("L2", [P, Q], can_issue=[P, Q])
        return b
    b = pp_world()
    b.process_revocation(P)
    b.close_grant("L1")
    r, _ = b.issue_without_assertion("L2", P, now=100)
    check("PP-1 L2 issuance via P refused after L1 closed", r, REVOKED_PARENT)
    r = b.admit_assertion("L2", P, assertion_exp=5000, now=100)
    check("PP-1 L2 stale P assertion refused", r, REVOKED_PARENT)
    r, _ = b.issue_without_assertion("L2", Q, now=100)
    check("PP-2 Q control admitted", r, ADMITTED)
    b.add_grant("L3", [(C, "P")], can_issue=[(C, "P")])
    r, _ = b.issue_without_assertion("L3", (C, "P"), now=100)
    check("PP-2 (C,P) control admitted", r, ADMITTED)
    bm = pp_world(mode="per-grant")
    bm.process_revocation(P)
    bm.close_grant("L1")
    r, _ = bm.issue_without_assertion("L2", P, now=100)
    check("PP-M per-grant tombstone mutant fails PP-1 (admits)", r, ADMITTED)

    # ---- US: unseen assertion and tolerated skew (tR=1000, exp=990, skew=300)
    def us_world(forget_on_expiry=False, horizon_skew=True):
        b = B(skew=300 if horizon_skew else 0)
        b.add_grant("L", [P, Q, (C, "P")], can_issue=[P, Q, (C, "P")])
        b._mint("L", P, exp=500)
        if forget_on_expiry:
            b.forget_when_token_expires = True
        b.process_revocation(P)
        if forget_on_expiry:
            b.known_revocations.discard(P)   # mutant: forgot when last token expired
        return b
    b = us_world()
    r = b.admit_assertion("L", P, assertion_exp=990, now=1289)
    check("US-1 unseen assertion within skew refused as REVOKED_PARENT", r, REVOKED_PARENT)
    r = b.admit_assertion("L", P, assertion_exp=990, now=1291)
    check("US-2 out-of-horizon refusal is EXPIRED, not the record", r, EXPIRED)
    r = b.admit_assertion("L", Q, assertion_exp=990, now=1289)
    check("US-3 Q control accepted within skew", r, ADMITTED)
    r = b.admit_assertion("L", (C, "P"), assertion_exp=990, now=1289)
    check("US-3 (C,P) control accepted within skew", r, ADMITTED)
    bm = us_world(forget_on_expiry=True)
    r = bm.admit_assertion("L", P, assertion_exp=990, now=1289)
    check("US-M1 forget-on-expiry mutant fails US-1 (admits)", r, ADMITTED)
    bm = us_world()
    # Mutant horizon: the record is forgotten at exp (990) instead of
    # exp + tolerated skew (1290); the assertion, still within its
    # acceptance window at 1289, is then wrongly admitted.
    bm.known_revocations.discard(P)
    r = bm.admit_assertion("L", P, assertion_exp=990, now=1289)
    check("US-M2 no-skew-horizon mutant fails US-1 (admits)", r, ADMITTED)

    failed = [x for x in results if not x[1]]
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" ({detail})"))
    print(f"revocation-record group: {len(results) - len(failed)}/{len(results)} frozen expectations met")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run())
