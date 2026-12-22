# Addendum — frozen expectations for GA-18 and GA-19

Frozen: 2026-12-21, **before** any code implementing these cases was
written. This file is committed ahead of the implementation commit;
the git history of branch `guardaid-interop-v0.3` is the timestamp.
These cases extend the six-property comparison (Workstream 2); the
original 20 cases and their frozen expectations in EXPECTATIONS.md
are unchanged and are not restated by this addendum.

Both cases make executable one of Chris Hopley's two open questions
to the GUARDAID authors (OAuth list, 21 Dec 2026, 04:57 PST),
unanswered as of 21 Dec 2026, 16:57 UTC. Pinned inputs, keys and
times are exactly those of cases.json (cancellation signed t=1000,
received t=1002, period 1 seals t=1010).

## GA-18 — Open period: no held evidence before the covering seal (Q2)

- Property (six-property matrix): P4, held-evidence limb.
- Question: between the dispenser's receipt of the cancellation
  (t=1002) and the close of the covering period (seal at t=1010),
  what can the principal show a third party?
- GUARDAID verdict, frozen: **NOT SPECIFIED IN v0.3** — neither
  draft-martinez-guardaid-00 nor the v0.3 list answers describe a
  pre-seal evidence mechanism: no period length is fixed in the core
  for a dispenser log, and no inclusion proof for an open period is
  described. (In -00, §11.5 period sealing is specified for the
  service record; the dispenser log exists only in the v0.3 list
  answers, which say nothing about the open period.)
- Model expectation, frozen: with the cancellation recorded but the
  period still open, a claim query returns `not_found` and the
  principal's held evidence is **none**. After the seal, the same
  query returns the entry (that is GA-03/GA-07 territory, already
  covered). The case asserts only the pre-seal state.

## GA-19 — Claim-query response carries no response-level signature (Q1)

- Property (six-property matrix): P4, independent-verification limb.
- Question: is the claim-query response itself a signed artefact a
  third party can verify offline, or is offline verification
  available only indirectly, through the period seal and inclusion
  proof carried inside the response?
- GUARDAID verdict, frozen: **PARTIALLY SATISFIES** — offline
  verification of the *entry* is specified (§11.5 inclusion proof
  against the sealed root, seal signed by the keeper's key), but no
  response-level signature over the query response is specified in
  draft-martinez-guardaid-00 or the v0.3 list answers.
- Model expectation, frozen: the claim-query export contains no
  response-level signature field; `verify_export` succeeds offline
  using only the exported entry, its inclusion proof, the period
  seal and the dispenser's public seal key. Both halves are asserted:
  absence of a response signature, and sufficiency of the seal +
  proof for the entry itself.

## Reporting

Results are reported in `results/RUN-REPORT-ADDENDUM-GA18-GA19.md`
and in the machine-readable run report, separately from the original
20-case tally (17 property cases + 3 controls; 12 SATISFIES /
1 PARTIALLY SATISFIES (GA-03) / 2 DOES NOT SATISFY (GA-04, GA-08) /
2 NOT SPECIFIED (GA-15, GA-16)). With this addendum the package has
22 executable cases: 19 property cases + 3 controls.


> **§11.5 citation note (22 Dec 2026):** §11.5's "a single signed response format" occurs only in the evidence-on-request extension sentence. It is not tied to the claim query, does not say who signs, and does not answer Q1 (GA-19) or Q2 (GA-18). Both frozen verdicts and both model outcomes are unchanged.
