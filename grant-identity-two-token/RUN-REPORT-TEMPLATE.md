# Independent run report — two-token multiple-parent experiment

- Implementer / system:
- Date and environment:
- Code or deployment version evaluated:
- Dependency rule implemented (EITHER / BOTH / none stated):
- Test clock: **fix the test clock, or set token lifetimes, so that
  neither token can expire between the before and after reads.** (Expiry
  between reads invalidates the comparison; the reference model has no
  token expiry, and a run must not leave this implicit.)

## Primary result — resource-server-visible introspection responses

Record the four introspection calls exactly as the resource server sees
them. This table is the result another implementer can repeat without
access to the issuing server's internal records.

| # | Checkpoint | Token | HTTP status | Returned `active` |
|---|---|---|---|---|
| 1 | After both tokens issued, before B processes P's revocation | T1 (from P) | | |
| 2 | Same checkpoint | T2 (from Q) | | |
| 3 | After B processes P's revocation, fresh introspection | T1 (from P) | | |
| 4 | Same checkpoint | T2 (from Q) | | |

Recording rules: if a call fails, record the error and leave `active`
blank. Check 3 passes only on a successful response returning
`active=false`. Expected (frozen): checks 1–2 `active=true`; check 3
`active=false`; check 4 `active=true`; the local grant L continues and
no event ending L is emitted.

## Operator note (optional) — the issuing server's internal observation

Separately from the resource-server-visible responses above, the
operator of B may record what B's own parent-relationship records show:
which parent relationships B retained at each checkpoint, and whether
each token's parent status resolves through them. In the reference
model's O1 observation (EXPECTATIONS-ADDENDUM-2026-12-23.md), a
latest-parent-only record leaves the first token's parent UNRESOLVED at
the before checkpoint. This note is evidence about B's records; it is
not a substitute for the introspection responses above, and a run
report is complete without it.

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
