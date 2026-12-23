# Independent run report — two-token multiple-parent experiment

- Implementer / system:
- Date and environment:
- Code or deployment version evaluated:
- Dependency rule implemented (EITHER / BOTH / none stated):

## Main case (fresh introspection; issuance order P then Q; revoke (A, P))

| Observation | Expected (frozen) | Observed |
|---|---|---|
| T1 before revocation | Active | |
| T2 before revocation | Active | |
| T1 after processing P revocation | Inactive | |
| T2 after processing P revocation | Active | |
| L after P revocation | Continues | |
| Event ending L | Absent | |
| Relied-upon parent recorded for T2's read | (A, Q) | |

## Controls run (C1–C10 as applicable)

| Control | Expected | Observed | Notes |
|---|---|---|---|
| C1 reversed order | T1 Active, T2 Inactive | | |
| C3 / C4 dependency rule | per EXPECTATIONS.md | | |
| C5 same identifier, other issuer | T3 Active | | |
| C9 cached vs fresh | cached Active, fresh Inactive | | |

## Differences and their explanation

(State plainly where the implementation's semantics differ from the
frozen expectations and why — e.g. latest-parent-only recording, a
different dependency rule, or per-grant rather than per-token
parentage. A difference explained is a useful result; do not adjust
the expectations to match the run.)
