# EXPECTATIONS — REVISED 22 December 2026 (oracle clarification, frozen before implementation)

Status: FROZEN BEFORE IMPLEMENTATION, 22 Dec 2026 (corrections cycle).
This revision is ADDITIVE. It does not modify, and must never be used to
edit in place, either frozen artefact:

1. EXPECTATIONS.md of the baseline grant-identity evaluation (frozen at
   commit 51842114303f1d7dac1489694f7aa7cfc633e74f; implementation and
   author-run report at ba205b51b4d11226a49cc3ea5285e5bbf9fe46ff).
   Its 12 cases / 23 checks and every expectation in it are unchanged.
2. EXPECTATIONS-ADDENDUM.md (frozen 22 Dec 2026, addendum cycle), which
   froze the P1–P8 matched-payment matrix and the H2 / H2-R2 separation.

This revision supersedes BY ADDITION the parts of the addendum and of the
prepared (unexecuted) module `payment_binding.py` that a static review on
22 Dec 2026 (REVIEW-2026-12-22-1318, private working record) found
defective. The three defects, and the corrections frozen here, are:

- D1. The ID factor was never isolated. Because each payment's base
  receipt embeds its operation ID, presenting B's evidence against A
  fails BOTH factors; the addendum's claim that P3 "shows the ID factor
  alone can defeat it" was incorrect for target A. P3 and P6-reject-id
  were also the same presentation listed twice, as were P1 and P4-B.
- D2. The digest was compared, not recomputed: the prepared module
  compared two stored digest strings, and its evidence object did not
  carry the base receipt, so recomputation was impossible as structured
  — contradicting the addendum's own frozen requirement ("recomputed,
  not merely carried"). The prepared module also never read the outcome
  field: both factors matching yielded ESTABLISHED even with the outcome
  absent, None, or "pending".
- D3. The H2-R2 decision decided on unchecked inputs: it ignored the
  record's grant and issuer, had no authority requirement, crashed on an
  unavailable record, never received the payment request as an input,
  and the module docstring's claim that H2 and H2-R2 "neither calls the
  other" was false.

All data synthetic. No wire format is proposed. Digests use canonical
JSON (sorted keys, compact separators) + SHA-256, the baseline
evaluation's convention; EMILIA specifies JCS and NO JCS conformance is
claimed. The synthetic model tests a subset of EMILIA -09 §7's binding
requirements; EMILIA conformance, full verifier behaviour, and working-
group adoption are NOT claimed anywhere in this work.

Attribution (unchanged from the addendum): matched-payment scenario —
Festus Jejelowo (EVID-563). Provider-status step and the identical-
except-operation-ID pair — Iman Schrock (EVID-564). Two-factor
decomposition of the lookup check — Festus Jejelowo, Gmail
1a29cb2580293c0c (EVID-570). Binding machinery — EMILIA -09 §7 (prior
art). Evaluation design and this revision — Arjun Garg / Agorail Labs.

---

## Part A — Vocabulary: evidence findings vs payment findings

Every outcome query returns BOTH findings, as separate fields:

- **Evidence finding** — what the presented evidence establishes for the
  queried operation: ESTABLISHED (binding established AND a final
  outcome established; see Part C) or NOT_ESTABLISHED (the evidence is
  rejected for this operation, for a stated reason). Absence of evidence
  and provider unavailability are NOT evidence findings; they are
  recorded as evidence finding NONE with the reason stated.
- **Payment finding** — the state of the queried operation's outcome:
  ESTABLISHED only when the evidence finding is ESTABLISHED; otherwise
  UNRESOLVED. A rejected presentation therefore leaves the payment
  UNRESOLVED; "the evidence was rejected" and "the payment is
  unresolved" are distinct statements about distinct subjects and must
  never be collapsed into one verdict (this corrects the addendum's
  P3 wording, which used NOT_ESTABLISHED and UNRESOLVED for the same
  cell).

## Part B — The two binding factors, reported separately, with the dependency stated

- F-ID: the operation identifier bound in the evidence equals the
  queried operation's identifier.
- F-DG: the base-receipt digest check, BY RECOMPUTATION (Part C).

Both factors are evaluated and reported separately in every case; a
combined verdict is derivable from the pair, never a substitute for it.

**Dependency statement (honest limit, part of the freeze).** In this
construction each base receipt embeds its operation ID, so the receipt
digest is computed over a document that includes the operation ID. A
digest match therefore entails that the receipt's own ID matches; the
two checks are SEPARATELY REPORTED checks, NOT two independent
protections. F-ID still discriminates provider records that carry the
operation ID and the digest as separate fields — which is exactly the
shape of the provider lookup in Part D, case M3 — but no claim of
independent protection is made. Any text describing the two factors as
independent protections fails these expectations.

## Part C — Digest recomputation and final-outcome validation

C1. **Evidence carries the receipt.** Outcome evidence presented to the
verifier MUST include the base receipt it reports on, the operation
identifier it binds, a carried base-receipt digest, and an outcome
field. (A trusted-precomputation boundary was considered and rejected
for this model: the design can carry the receipt, so it does.)

C2. **Recomputation.** The verifier recomputes the digest from the
PRESENTED base receipt during verification. F-DG passes only if BOTH:
  (a) recompute(presented receipt) equals the digest carried in the
      evidence (internal consistency — a receipt mutated after issuance
      with its cached digest field left unchanged FAILS here); and
  (b) recompute(presented receipt) equals recompute(queried payment's
      base receipt) (the evidence binds THIS operation's receipt).
The reason string must say which sub-check failed.

C3. **Binding and outcome are separate findings.** The verifier reports
`binding` (ESTABLISHED iff F-ID and F-DG both pass) separately from the
outcome finding. Establishment of an outcome requires BOTH binding
established AND an outcome value that is present and final.

C4. **Final outcomes.** The supported final outcome values in this
model are "settled" and "failed". Any other value — including
"pending", a missing outcome field, or outcome=None — is NOT a final
outcome: binding may be established, but no outcome is established and
the payment finding is UNRESOLVED, with the reason recorded
("outcome absent" / "outcome not final: pending"). An ESTABLISHED
payment finding means: the evidenced outcome of the operation the
evidence binds, under the profile that carries it. It is never a
settlement verification, and settlement is never inferred from an
authorization receipt.

C5. **Absence vs unavailability are distinct.** No evidence presented
(P5) and provider unavailable (P7) both leave the payment UNRESOLVED,
but they are different cases with different recorded reasons and must
not share an input representation: absence is "no evidence"; provider
unavailability is an explicit provider status, not the absence of a
message.

## Part D — The corrected control matrix (target A), with the historical account preserved

Setup unchanged: synthetic payments A and B, identical in principal,
issuer, grant identifier, grant revision, payee, currency, amount
(EUR 50), authorized action and enforcement conditions; they differ ONLY
in operation identifier (op-A, op-B). dg-A / dg-B are the digests of A's
and B's base receipts. Both payments pass authorization and enforcement
checks; A's response is lost; B's valid outcome evidence is available.

| Case | Presentation (queried for A unless stated) | F-ID | F-DG | Evidence finding | Payment finding |
|---|---|---|---|---|---|
| M1 / P6-accept | Provider lookup for A returns A's own evidence: op-A, A's receipt, final outcome | pass | pass (a)+(b) | ESTABLISHED | A ESTABLISHED |
| M2 (= P2, = P6-reject-digest) | Evidence naming op-A but binding B's receipt (digest dg-B) | pass | fail (b) | NOT_ESTABLISHED — digest does not recompute to A's base receipt; the correct operation ID does not rescue it | A UNRESOLVED |
| M3 (NEW; synthetic provider record) | Provider record carrying op-B as its operation field but A's receipt and dg-A | FAIL | pass (a)+(b) | NOT_ESTABLISHED — evidence binds a different operation identifier | A UNRESOLVED |
| M4 (= P3, = P6-reject-id) | B's own valid evidence (op-B, B's receipt, dg-B) | FAIL | fail (b) | NOT_ESTABLISHED — binds a different operation; its digest is B's, not A's | A UNRESOLVED |
| B-pos (= P1, = P4-B) | B's own valid evidence, queried for B | pass | pass | ESTABLISHED | B ESTABLISHED |
| P4 (pair) | B-pos run together with: A queried with no A-evidence | — | — | (B: ESTABLISHED) | B ESTABLISHED; A UNRESOLVED |
| P5 | No evidence presented for A | — | — | NONE (absence) | A UNRESOLVED |
| P7 | Provider lookup for A: provider unavailable (explicit status) | — | — | NONE (provider unavailable) | A UNRESOLVED |

**On M3.** No receipt-derived artifact can carry dg-A with op-B,
because dg-A is computed over a receipt naming op-A. M3 is therefore an
explicitly SYNTHETIC PROVIDER RECORD — a provider response whose
operation field and digest field disagree — labelled as such wherever
it appears. It is the only presentation that isolates F-ID, and it
exists because real provider records carry the two fields separately
(Festus's lookup check). Its synthetic character must be stated, not
hidden.

**Historical account (preserved, not rewritten).** The addendum's P1–P8
numbering stands as the historical record. This revision de-duplicates
execution, not history: P3 and P6-reject-id were the same presentation
(now M4); P1 and P4-B were the same presentation (now B-pos); P2 and
P6-reject-digest were the same presentation (now M2); P6 is realised as
the provider-lookup family M1 (accept), M2 (reject-digest), M3/M4
(reject-id). Every historical P-case maps to at least one executed case
above or in Part E; the mapping must appear in the run report.

## Part E — Added controls (frozen by this revision)

| Case | Presentation | Expected |
|---|---|---|
| N1 | A's evidence, both factors pass, outcome field ABSENT | binding ESTABLISHED; evidence finding NOT_ESTABLISHED (outcome absent); A UNRESOLVED |
| N2 | A's evidence, both factors pass, outcome=None | as N1 (outcome absent) |
| N3 | A's evidence, both factors pass, outcome="pending" | binding ESTABLISHED; evidence finding NOT_ESTABLISHED (outcome not final); A UNRESOLVED |
| N4 | Evidence for A with the operation-ID field MISSING, receipt and digest correct | F-ID fail (recorded as missing, not merely unequal); NOT_ESTABLISHED; A UNRESOLVED |
| N5 | A's evidence with its base receipt MUTATED after issuance (amount changed), carried digest field unchanged | F-DG fail sub-check (a) — recomputation does not match the carried digest; NOT_ESTABLISHED; A UNRESOLVED |
| N6 / P8 | Two authoritative artifacts for A, both fully bound, final outcomes "settled" and "failed" | Explicit CONFLICT; binding correctness does not resolve contradictory content; A UNRESOLVED pending resolution of the conflict |
| N7 | Two authoritative artifacts for A, both fully bound, same final outcome | ESTABLISHED (consistent evidence) |
| N8 | Authorization succeeds for A; no execution/outcome evidence exists | Execution outcome UNKNOWN — recorded as A UNRESOLVED with reason "authorization is not execution evidence"; settlement never inferred |

## Part F — H2 preserved; H2-R2 corrected

### F.1 H2 (original case — PRESERVED byte-for-byte in the record)

| Case | History | Q-APP expected | Q-EFF expected |
|---|---|---|---|
| H2 | Same grant ID, terms subsequently narrowed R1→R2, only REV_BOUND(R1) evidence | ESTABLISHED for R1 (historical); NOT_ESTABLISHED for R2 | INDETERMINATE from approval evidence alone |

H2-eff remains INDETERMINATE. The baseline verdicts (R1 approval
ESTABLISHED, R2 approval NOT_ESTABLISHED, H2-eff INDETERMINATE) are
FIXTURE ASSUMPTIONS reproducing the verified baseline outputs of the
frozen suite (expectations 5184211, implementation ba205b5, 23/23,
independently reported as rerun by Iman Schrock — EVID-558). They are
labelled as fixture assumptions wherever the corrected module uses
them; the corrected module must not present them as a fresh derivation.

### F.2 H2-R2 (separate case — corrected decision procedure)

Provenance unchanged: decision question — Iman Schrock (EVID-560);
separation into a check against the issuer's current record — Festus
Jejelowo (Gmail 1a29cb2580293c0c).

Inputs, all explicit:
- The baseline H2 fixture (F.1).
- An authoritative current-state record for the grant, carrying at
  minimum: issuer, grant identifier, current revision, current terms,
  and a source marker identifying it as the issuer's current grant
  record.
- The payment request under decision: action and amount (and currency),
  as explicit inputs — for the frozen case, action "pay", EUR 50.

Decision procedure requirements (the D3 corrections):
- R1. **Same-grant check.** The record's (issuer, grant identifier)
  must equal the grant under decision. A record for a different grant
  or a different issuer CANNOT decide this grant's payment.
- R2. **Authority check.** The record must carry the issuer-current-
  record source marker. A record without it is not authoritative for
  this decision.
- R3. **Cannot-decide outcomes.** If the record is unavailable, or
  fails R1 or R2, the decision question returns INDETERMINATE
  (cannot decide) — never DENIED, never Authorized, and never an
  exception/crash. H2-eff is unaffected in all these cases.
- R4. **The request is decided, not the action list.** The decision
  checks the requested action against the current terms' actions AND
  the requested amount against the current terms' applicable cap. The
  conclusion is a decision about THAT request.

Frozen cases:

| Case | Inputs | Expected findings |
|---|---|---|
| H2-R2 (main) | Issuer's current record: same (iss, grant), revision R2, read-only terms (actions ["read"], pay cap 0); request pay EUR 50 | Identity Same; historical approval of R1 ESTABLISHED; approval of R2 NOT_ESTABLISHED; current payment permission Absent; decision DENIED (action absent from R2; caps are not the reason); historical signature validity Preserved; actual execution Not inferred; H2-eff (without the record) INDETERMINATE |
| H2-R2-WRONG-GRANT | Record as above but for a different grant identifier | Decision INDETERMINATE (record does not describe this grant); no denial recorded against this grant |
| H2-R2-WRONG-ISSUER | Record as above but from a different issuer | Decision INDETERMINATE |
| H2-R2-UNAVAILABLE | No current-state record (None) | Decision INDETERMINATE (cannot decide); no exception |
| H2-R2-NON-AUTHORITATIVE | Record with same (iss, grant) but no issuer-current-record source marker | Decision INDETERMINATE |
| H2-R2-CAP | Record: same grant, revision R2', terms actions ["pay","read"], pay cap EUR 10; request pay EUR 50 | Decision DENIED on the amount (action present, amount above cap) — proves the amount is actually checked |
| H2-R2-ALLOW | Record: same grant, revision R1 still current, terms actions ["pay","read"], pay cap EUR 1000; request pay EUR 50 | Decision AUTHORIZED for this request (positive control) |

Separation rule (unchanged): an implementation that answers H2-eff as
DENIED, or the H2-R2 main case as INDETERMINATE, fails these
expectations; so does one that lets a wrong-grant, wrong-issuer,
non-authoritative or unavailable record produce a decision.

### F.3 Module-truthfulness requirement

Documentation shipped with the corrected module must be true of the
code. In particular the prepared module's claim that the H2 and H2-R2
functions "neither calls the other" was false (H2-R2 called the H2
function); the corrected module must either make the claim true (both
read the shared, cited baseline fixture; neither case function calls
the other) or not make it. This freeze requires the former.

## Execution status

Frozen 22 Dec 2026 under Arjun Garg's explicit repository-execution
approval of the same date. Implementation follows this freeze; the
baseline 23 checks must still run and pass unchanged alongside Parts
D–F. If a run result contradicts a frozen expectation in this document,
the run stops and the contradiction is reported; the freeze is not
edited to fit the result.
