#!/usr/bin/env python3
"""Two-token multiple-parent experiment (synthetic model).

Implements the frozen DESIGN.md / EXPECTATIONS.md in this directory:
issuer B holds local grant L with authenticated parents (A, P) and
(A, Q); tokens derive from one parent each; revocation of (A, P) is
processed by pair lookup. Companion semantics:
draft-garg-oauth-grant-identifier-00 Sections 7-9.

Standard library only. No real deployment is modelled; the
latest-parent-only control is a deliberately inadequate baseline of
this package, not a description of any implementer's server.
"""
import json


class Grant:
    def __init__(self, issuer, gid, revision=1):
        self.issuer, self.gid, self.revision = issuer, gid, revision
        self.live = True

    @property
    def pair(self):
        return (self.issuer, self.gid)


class LocalGrant(Grant):
    def __init__(self, issuer, gid, dependency="EITHER"):
        super().__init__(issuer, gid)
        self.dependency = dependency      # "EITHER" | "BOTH" | None (unavailable)
        self.parents = []                 # [(issuer, gid)] authenticated edges, retained in full
        self.events = []                  # events B emitted

    def add_parent(self, grant):
        if grant.pair not in self.parents:
            self.parents.append(grant.pair)

    def set_dependency(self, rule):
        if rule != self.dependency:
            self.dependency = rule
            self.revision += 1            # rule change = new revision (companion S8)


class LatestOnlyLocalGrant(LocalGrant):
    """Deliberately inadequate baseline: retains only the latest parent."""
    def add_parent(self, grant):
        self.parents = [grant.pair]


class Token:
    def __init__(self, name, local, parent):
        self.name, self.local, self.parent = name, local, parent.pair
        self.revoked = False
        self.issuance_record = {"token": name, "parent": parent.pair,
                                "local": local.pair}


class World:
    def __init__(self, local_cls=LocalGrant, dependency="EITHER"):
        self.grants = {}                  # pair -> Grant
        self.L = local_cls("B", "L", dependency=dependency)
        self.grants[self.L.pair] = self.L
        self.tokens = {}
        self.revoked = set()              # pairs revoked

    def upstream(self, issuer, gid):
        g = Grant(issuer, gid)
        self.grants[g.pair] = g
        return g

    def issue(self, name, parent):
        self.L.add_parent(parent)
        t = Token(name, self.L, parent)
        self.tokens[name] = t
        return t

    def revoke(self, pair):
        self.revoked.add(pair)
        g = self.grants.get(pair)
        if g is not None:
            g.live = False

    def parent_live(self, pair):
        return pair not in self.revoked

    def parent_revoked_known(self, pair):
        """B can act on a parent's revocation only through the parent
        relationships it retained: an edge it discarded cannot be
        resolved, which is exactly the latest-only failure mode."""
        return pair in self.L.parents and pair in self.revoked

    def local_status(self):
        """-> 'CONTINUES' | 'ENDED' | 'UNKNOWN'"""
        if self.L.dependency is None:
            return "UNKNOWN"
        live = [not self.parent_revoked_known(p) for p in self.L.parents]
        if self.L.dependency == "BOTH":
            return "CONTINUES" if all(live) else "ENDED"
        return "CONTINUES" if any(live) else "ENDED"   # EITHER

    def process_revocations(self):
        """Emit the L-ending event exactly once if L has ended."""
        if self.local_status() == "ENDED" and not self.L.events:
            self.L.events.append({"event": "local_grant_ended",
                                  "subject": self.L.pair})

    def introspect(self, name, cached=None):
        if cached is not None:
            return cached[name]
        t = self.tokens[name]
        active = (not t.revoked
                  and not self.parent_revoked_known(t.parent)
                  and self.local_status() == "CONTINUES")
        return active

    def snapshot(self):
        return {n: self.introspect(n) for n in self.tokens}

    def relied_upon_parent(self, name):
        """The parent a surviving token's read relies on (companion S8)."""
        t = self.tokens[name]
        return t.parent if self.introspect(name) else None


def build(order=("P", "Q"), local_cls=LocalGrant, dependency="EITHER"):
    w = World(local_cls=local_cls, dependency=dependency)
    P, Q = w.upstream("A", "P"), w.upstream("A", "Q")
    by_name = {"P": P, "Q": Q}
    w.issue("T1", by_name[order[0]])
    w.issue("T2", by_name[order[1]])
    return w, P, Q


def run_all():
    out = {}
    # Main case
    w, P, Q = build()
    out["main_before"] = {"T1": w.introspect("T1"), "T2": w.introspect("T2")}
    w.revoke(P.pair); w.process_revocations()
    out["main_after"] = {
        "T1": w.introspect("T1"), "T2": w.introspect("T2"),
        "L": w.local_status(),
        "event_ending_L": len(w.L.events) > 0,
        "relied_upon_for_T2": w.relied_upon_parent("T2"),
    }
    # C1 reversed order
    w, P, Q = build(order=("Q", "P"))
    w.revoke(P.pair); w.process_revocations()
    out["C1"] = {"T1": w.introspect("T1"), "T2": w.introspect("T2"), "L": w.local_status()}
    # C2 latest-only mutant
    w, P, Q = build(local_cls=LatestOnlyLocalGrant)
    retained = list(w.L.parents)
    w.revoke(P.pair); w.process_revocations()
    out["C2"] = {"retained": retained, "T1": w.introspect("T1")}
    # C3 BOTH
    w, P, Q = build(dependency="BOTH")
    w.revoke(P.pair); w.process_revocations()
    out["C3"] = {"T1": w.introspect("T1"), "T2": w.introspect("T2"),
                 "L": w.local_status(),
                 "event_subjects": [e["subject"] for e in w.L.events]}
    # C4 UNAVAILABLE
    w, P, Q = build(dependency=None)
    w.revoke(P.pair)
    out["C4"] = {"L": w.local_status()}
    # C5 same identifier, different issuer
    w, P, Q = build()
    PC = w.upstream("C", "P")
    w.issue("T3", PC)
    w.revoke(P.pair); w.process_revocations()
    out["C5"] = {"T3": w.introspect("T3")}
    # C6 parent revision change (no revocation)
    w, P, Q = build()
    P.revision += 1
    out["C6"] = {"T1": w.introspect("T1"), "L_id": w.L.gid}
    # C7 dependency-rule change
    w, P, Q = build(dependency="BOTH")
    before = (w.L.gid, w.L.revision)
    w.L.set_dependency("EITHER")
    out["C7"] = {"id_before": before[0], "id_after": w.L.gid,
                 "rev_before": before[1], "rev_after": w.L.revision}
    # C8 child-only revocation
    w, P, Q = build()
    child = Grant("B", "L-child")
    w.grants[child.pair] = child
    w.revoke(child.pair)
    out["C8"] = {"T1": w.introspect("T1"), "T2": w.introspect("T2"), "L": w.local_status()}
    # C9 stale vs fresh
    w, P, Q = build()
    snap = w.snapshot()
    w.revoke(P.pair); w.process_revocations()
    out["C9"] = {"cached_T1": w.introspect("T1", cached=snap),
                 "fresh_T1": w.introspect("T1")}
    # C10 historical record vs current authorization
    out["C10"] = {"issuance_record_exists": "issuance_record" in dir(w.tokens["T1"]) or bool(w.tokens["T1"].issuance_record),
                  "T1_current": w.introspect("T1")}
    # O1 (addendum frozen 2026-12-23): intermediate observation, after both
    # tokens are issued and before any revocation is processed, resolving
    # each token's parent status through B's RETAINED parent relationships.
    def observe_resolved(world, tid):
        parent = world.tokens[tid].parent
        if parent not in world.L.parents:
            return "UNRESOLVED"
        return "INACTIVE" if world.parent_revoked_known(parent) else "ACTIVE"
    w, P, Q = build()
    out["O1"] = {"T1": observe_resolved(w, "T1"), "T2": observe_resolved(w, "T2")}
    w, P, Q = build(local_cls=LatestOnlyLocalGrant)
    out["O1_latest_only"] = {"T1": observe_resolved(w, "T1"),
                             "T2": observe_resolved(w, "T2")}
    return out


EXPECTED = {
    "main_before": {"T1": True, "T2": True},
    "main_after": {"T1": False, "T2": True, "L": "CONTINUES",
                   "event_ending_L": False, "relied_upon_for_T2": ("A", "Q")},
    "C1": {"T1": True, "T2": False, "L": "CONTINUES"},
    "C2": {"retained": [("A", "Q")], "T1": True},   # mutant: T1 wrongly active
    "C3": {"T1": False, "T2": False, "L": "ENDED",
           "event_subjects": [("B", "L")]},
    "C4": {"L": "UNKNOWN"},
    "C5": {"T3": True},
    "C6": {"T1": True, "L_id": "L"},
    "C7": {"id_before": "L", "id_after": "L", "rev_before": 1, "rev_after": 2},
    "C8": {"T1": True, "T2": True, "L": "CONTINUES"},
    "C9": {"cached_T1": True, "fresh_T1": False},
    "C10": {"issuance_record_exists": True, "T1_current": False},
    "O1": {"T1": "ACTIVE", "T2": "ACTIVE"},
    "O1_latest_only": {"T1": "UNRESOLVED", "T2": "ACTIVE"},
}


def main():
    observed = run_all()
    failures = []
    for section, fields in EXPECTED.items():
        for key, want in fields.items():
            got = observed[section][key]
            got = list(got) if isinstance(got, tuple) else got
            want = list(want) if isinstance(want, tuple) else want
            if got != want:
                failures.append(f"{section}.{key}: got {got}, expected {want}")
    # The mutant must differ from the correct model on the main case's T1-after.
    if observed["C2"]["T1"] == observed["main_after"]["T1"]:
        failures.append("C2 mutant NOT distinguished from the correct model")
    # O1 discrimination: the latest-only baseline must NOT observe T1 as
    # ACTIVE at the intermediate point (addendum, frozen 2026-12-23).
    if observed["O1_latest_only"]["T1"] == observed["O1"]["T1"]:
        failures.append("O1 does NOT distinguish the latest-only baseline "
                        "at the intermediate point")
    print(json.dumps(observed, indent=2, default=str))
    if failures:
        print("FAIL: " + "; ".join(failures))
        return 1
    print("PASS: main case (6 frozen observations) + controls C1-C10 all match "
          "the frozen expectations; the latest-parent-only baseline is "
          "distinguished on T1-after; O1 (addendum 2026-12-23) holds: both "
          "tokens observably ACTIVE through retained parent relationships "
          "before revocation, and the latest-only baseline is distinguished "
          "at that point as well (T1 UNRESOLVED).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
