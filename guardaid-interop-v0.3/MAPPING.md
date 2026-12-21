# Mapping — the six properties ↔ the seventeen property cases

This document exists so that nobody has to guess, and so that the two
tallies are never merged. The six properties (Thomas Madaras, 21 Dec
2026) and the package's cases were written independently, at different
granularities, for different purposes. The mapping is many-to-many.

## The two tallies, kept separate

- **Package tally (unchanged, corrected accounting):** 20 executable
  cases = 17 property cases (GA-01…GA-17) + 3 controls (PC-01, NC-01,
  NC-02). Frozen GUARDAID verdicts over the 17 property cases:
  **12 SATISFIES / 1 PARTIALLY SATISFIES (GA-03) / 2 DOES NOT SATISFY
  (GA-04, GA-08) / 2 NOT SPECIFIED (GA-15, GA-16).** Reference-model
  run: 20 of 20 pass. (The run report's prose once said "13 SATISFIES";
  the case-by-case count in `cases.json` is 12, and 12 is the number
  used everywhere in this workstream.)
- **Six-property tally (new, specification-level):** Supported (P1, P2,
  P3) / Partially supported (P4, P6) / Unsupported (P5). No property is
  scored "unspecified" as a whole; the two open claim-query questions
  are recorded inside P4, where they bite.
- These tallies do **not** add up to each other and must not be
  presented as doing so. A property can be "supported" while resting
  on cases whose frozen verdicts include a DOES NOT SATISFY limit
  (P4 is the example: GA-04 and GA-08 are part of why P4 is only
  partial).

## Case → property mapping

| Case | Frozen verdict | Maps to property | Role in that property |
|---|---|---|---|
| GA-01 | SATISFIES | P3, P4, P5 | Record of the presented cancellation (P3/P4); effect classified NOT ATTESTED from the entry (P5 boundary) |
| GA-02 | SATISFIES | P5, P6 | Completed action not undone — the past-tense limit of both properties |
| GA-03 | PARTIALLY SATISFIES | P4 | Evidence held only after claim-query export — the core reason P4 is partial |
| GA-04 | DOES NOT SATISFY | P4 | No proof if the cancellation never reached the dispenser (shared limit of any record-only design) |
| GA-05 | SATISFIES | P4 | Inclusion proof verifies offline — the strongest part of P4 |
| GA-06 | SATISFIES (negative control in substance) | P4 | Tampered entry fails inclusion — integrity of the P4 record |
| GA-07 | SATISFIES | P4 | Lost response recovered by re-query with the same receipt time |
| GA-08 | DOES NOT SATISFY (at that moment) | P4 | Query unavailable → UNKNOWN; the held-evidence gap |
| GA-09 | SATISFIES | P1, P2, P4 | Binding: proof for mandate A fails for mandate B — ties P4 evidence back to the P1 mandate and P2 action |
| GA-10 | SATISFIES (negative control in substance) | P4 | Altered raw package breaks signature/inclusion |
| GA-11 | SATISFIES | P2, P5, P6 | Pre-cancellation ticket still executes within the 65 s border — conforming under GUARDAID semantics; the observable P5/P6 limit |
| GA-12 | SATISFIES | P2, P6 | No new ticket after cancellation — the supported half of P6 |
| GA-13 | SATISFIES | P3 | Non-mandate-key cancellation unprocessed and logged — defines what counts as a P3 request |
| GA-14 | SATISFIES | P3 | Missing grant reference recorded as received, real reason stated |
| GA-15 | NOT SPECIFIED IN v0.3 | **none** | Privacy side-condition on P4's query; no property in Thomas's six covers it. It constrains how P4 evidence may be exposed; it does not evidence any of the six. |
| GA-16 | NOT SPECIFIED IN v0.3 | **none** | Disclosure minimisation of the P4 export; same status as GA-15. |
| GA-17 | SATISFIES | P4 | Two seals for one period both verify and flag the keeper |
| PC-01 | control (positive) | P1, P2, P3 | End-to-end validity anchor for the grant/action/request chain |
| NC-01 | control (negative) | P4 | Wrong-key seal fails |
| NC-02 | control (negative) | P4 | Seal recomputed after period close refused |
| GA-18 | NOT SPECIFIED IN v0.3 (addendum) | P4 | **New.** Open-period / pre-seal evidence gap (Chris's Q2) |
| GA-19 | PARTIALLY SATISFIES (addendum) | P4 | **New.** Claim-query response verifiability (Chris's Q1) |

## Property → case mapping (inverse view)

- P1: PC-01; GA-09.
- P2: GA-11, GA-12, PC-01; GA-09.
- P3: GA-01, GA-13, GA-14, PC-01.
- P4: GA-01, GA-03, GA-04, GA-05, GA-06, GA-07, GA-08, GA-09, GA-10,
  GA-17, GA-18, GA-19; controls NC-01, NC-02. Side-conditions (not
  evidence for P4): GA-15, GA-16.
- P5: GA-01, GA-02, GA-11.
- P6: GA-11, GA-12, GA-02.

## What the mapping shows

1. The original 17 cases were built around the *record* — eleven of
   them bear on P4 in some role. That is why a case-level tally and a
   property-level tally cannot be interchanged: P4 alone absorbs most
   of the case weight, while P1 and P2 rest largely on the spec's gate
   procedure and the positive control.
2. P5 has no case that could pass it, and that is the finding, not a
   gap in the cases: GA-01, GA-02 and GA-11 pass precisely by
   demonstrating that the evidence stops where P5 would begin.
3. GA-15 and GA-16 map to no property. They are not orphans: they are
   privacy constraints on the P4 mechanism, recorded as NOT SPECIFIED
   because v0.3 does not specify claim-query authentication or an
   export format.

## New cases GA-18 and GA-19 — why they exist

Both were added under the standing freeze rule: their expectations
were written and committed **before** any implementation
(`EXPECTATIONS-ADDENDUM-GA18-GA19.md`, frozen 2026-12-21, committed
ahead of the code change). Each exposes a distinction no existing case
tests, and each is one of Chris Hopley's two still-open questions,
made executable:

- **GA-18 (open period / pre-seal gap, Q2).** GA-03/GA-07/GA-08 all
  assume the covering period has sealed. None tests what the principal
  can show *between* receipt (t=1002) and the seal (t=1010). Frozen
  expectation: NOT SPECIFIED in -00 / v0.3 list material — no pre-seal
  evidence mechanism (fixed period length, open-period inclusion
  proof) is described. Model expectation: a claim query in the open
  period returns not_found and the principal holds no evidence yet.
- **GA-19 (claim-query response verifiability, Q1).** GA-05 tests
  offline verification of an *exported sealed entry*. None tests
  whether the *query response itself* is a signed, third-party-
  verifiable artefact. Frozen expectation: PARTIALLY SATISFIES —
  offline verification is available only indirectly, through the
  period seal and inclusion proof inside the response; no
  response-level signature is specified in -00 / v0.3 list material.
  Model expectation: the response carries no response-level signature
  field, and `verify_export` succeeds offline on the seal + proof
  alone.

With GA-18/GA-19 the package has 22 executable cases (19 property
cases + 3 controls). The original 20-case tally above is **not**
restated: the addendum cases carry their own frozen verdicts and are
reported separately in `results/RUN-REPORT-ADDENDUM-GA18-GA19.md`.
