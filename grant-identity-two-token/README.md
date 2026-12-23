# Two-token multiple-parent experiment — implementer evaluation package

Purpose: let an authorization-server implementer evaluate the companion
draft's parent-retention and dependency semantics (draft-garg-oauth-
grant-identifier-00, Sections 7–9) against their own system, without
adopting this reference model. Requested by Festus Jejelowo (OAuth list,
22 December 2026); model shape follows the per-token parentage Ilja
Radusch reported for his server.

## Run the reference model

```
python3 two_token.py
```

Exit 0 and a PASS line mean the model reproduces the frozen expectations
in EXPECTATIONS.md (frozen in commit b1e0a2f, before the implementation
in aabb8f4). Standard library only; no network; deterministic.

## Evaluate your own implementation

1. Reproduce the scenario with your server's own records: two upstream
   grants P and Q at issuer A; one local grant L at your server; a token
   issued from P, then a token issued from Q, both under L for the same
   resource server.
2. Take FRESH introspection for both tokens BEFORE processing the
   revocation (the O1 checkpoint in
   EXPECTATIONS-ADDENDUM-2026-12-23.md), under a fixed test clock so
   neither token can expire between the reads.
3. Process A's revocation of P.
4. Take FRESH introspection for both tokens again and record the six
   main observations from EXPECTATIONS.md, plus the relied-upon parent
   your decision record names for the surviving token. Four fresh
   introspections in total: two tokens, before and after.
5. Run the controls that apply to your architecture — at minimum C1
   (reversed issuance order), C3 or C4 (your dependency rule, or its
   absence), C5 (same identifier at another issuer), and C9 (cached vs
   fresh status).
6. Report with RUN-REPORT-TEMPLATE.md. Differences from the frozen
   expectations are findings, not failures of your server: several
   expectations encode semantics (full parent retention; dependency rule
   as a grant revision) that a deployment may legitimately not implement
   yet. The C2 latest-parent-only baseline is this package's own
   synthetic baseline, not a description of any real server: Ilja
   Radusch's server, the one run recorded under runs/, stores the
   parent with each token (he corrected an earlier description of his
   local grant record on 23 December 2026, after the run). The C2
   control exists to make the consequence of the latest-only choice
   observable, not to grade any server.

## Scenario ↔ draft-section mapping

| Scenario / control | Draft section |
|---|---|
| Main case (either-parent, P revoked) | §8 (either row), §9 |
| C1 reversed order | §7 retention |
| C2 latest-parent-only baseline | §7 (why retention is required) |
| C3 both-required | §8 (both row), §9 (event naming (B, L)) |
| C4 dependency unavailable | §8 (unavailable row) |
| C5 same identifier, other issuer | §3 pair naming |
| C6 parent revision change | §4 identity vs revision |
| C7 dependency-rule change | §8 (rule change = new revision) |
| C8 child-only revocation | §9 direction of propagation |
| C9 stale vs fresh status | §9 effect vs observed enforcement |
| C10 issuance record vs current authorization | §4 (evidence vs current state) |

## Adapter note

The model is deliberately storage-shaped, not wire-shaped: a World holds
grants, parent edges, tokens, and a revocation set. To adapt it, map
your server's grant records to (issuer, identifier) pairs, your
derivation records to parent edges, and your introspection/status
answers to the observation points. No claim, parameter, or protocol in
the companion draft needs to be implemented to run the evaluation.

## Addendum (23 December 2026) — O1 intermediate observation

At Iman Schrock's suggestion (OAuth grant-identifier thread, 23 December
2026), one observation was frozen additively in
`EXPECTATIONS-ADDENDUM-2026-12-23.md` and implemented: after B issues both
tokens and before B processes P's revocation, an introspection check
resolving parent status through B's retained parent relationships observes
both tokens ACTIVE. The latest-parent-only baseline is distinguished at
that same point — it cannot resolve T1's parent edge, so T1 is UNRESOLVED
there — which excludes the failure mode where a server that forgot P at
second issuance produces the right post-revocation answer for the wrong
reason. The original frozen expectations (main case, C1–C10) are unchanged
and still pass.

## Run-report structure (23 December 2026)

Following the thread discussion (Iman Schrock; Festus Jejelowo), the
run-report template now separates the primary result — the four
resource-server-visible introspection responses (checkpoint, token,
HTTP status, returned `active`), recorded under a fixed test clock so
neither token can expire between reads — from an optional operator note
about the issuing server's internal parent-relationship records, which
is where O1's UNRESOLVED belongs. A run can therefore be repeated and
scored from the resource server alone.

## Independent run (23 December 2026)

Ilja Radusch (Fraunhofer FOKUS) ran this package at 91ee21d against his
authorization server in CI: the main case met every frozen observation,
and his report — recorded verbatim in `runs/`, with the differences and
limits he stated, including one expectation (C2 at O1) not met on his
server and the reason — is the package's first independent
implementation run. Preparing the run also led his team to find and
correct a defect in their server (a single-token revocation had been
ending the local grant). See `runs/README.md`.

## Revocation-record group (23 December 2026)

`revocation_record.py` implements the additive group frozen in
EXPECTATIONS-ADDENDUM-REVOCATION-RECORD-2026-12-23.md: Iman Schrock's
no-assertion discriminator (a processed revocation refuses fresh
issuance via that parent even with no assertion presented and no live
token), Festus Jejelowo's pair persistence (the revocation record is
keyed by the (iss, grant) pair and survives the closure of any one
local grant that depended on it), and the unseen-assertion horizon
(retention covers assertions not yet seen, within the tolerated clock
skew; refusal inside the horizon is by the record, outside it by the
normal acceptance check). 17 of 17 frozen expectations, including the
three mutants that must fail. This group models the revised Section 7
of the -01 candidate; it is a synthetic model, not a server run.
