# Methodology — how the six-property assessments were derived

## Basis

1. **Specification text first.** Every assessment is grounded in a
   section of a published draft, cited in the matrix: GUARDAID
   draft-martinez-guardaid-00, GNA draft-madaras-guardsuite-gna-00,
   PRE-RCT draft-madaras-preauth-receipts-00, and
   draft-garg-oauth-revocation-acknowledgement-04. Full texts were
   read for this workstream (see SOURCE-REVIEW.md for what was read
   and the two places where a list characterisation of a section was
   imprecise).
2. **List material is labelled as list material.** GUARDAID "v0.3" has
   no published draft text. Where an assessment depends on the
   dispenser log or the claim query — mechanisms that exist only in
   the GUARDAID authors' OAuth list answers of 21 Dec 2026 — the
   matrix says so in the section column. No assessment silently
   promotes a list answer to draft text.
3. **Property definitions are Thomas's, verbatim.** The six properties
   and both caveats are quoted from Thomas Madaras's message of
   21 Dec 2026, 09:57 EST, and are not paraphrased in the matrix's
   property column.
4. **Interpretations were checked, not adopted.** Chris Hopley's
   reading of the three mechanisms was verified claim by claim
   against the texts (SOURCE-REVIEW.md). It is substantively correct;
   the two precision flags found there (the §11.5 service-record
   sourcing point; P1 needing the credential chain) are carried into
   the matrix rather than smoothed over.

## Assessment scale

- **Supported** — the mechanism, as specified, produces evidence of
  the property that a third party can verify from the artefacts the
  specification defines.
- **Partially supported** — the mechanism produces such evidence for
  part of the property, or under conditions the specification leaves
  open, and the matrix states which part and which condition.
- **Unsupported** — the mechanism, as specified, produces no evidence
  of the property. "Unsupported" is a statement about evidence, not
  about behaviour: P5 is unsupported because §9.5 by design sends
  nothing to the enforcement boundary, not because GUARDAID fails to
  stop issuance (it specifies that it stops, §7.6).
- **Unspecified** — used only inside a verdict (P4) and for individual
  cases (GA-15, GA-16, GA-18), where the texts available do not
  specify the mechanism at all.

## The two open questions, and where they move a verdict

Chris Hopley asked the GUARDAID authors on 21 Dec 2026 (04:57 PST),
and as of the latest mail in scope (21 Dec, 16:57 UTC) neither is
answered:

- **Q1** — is the claim-query response signed by the dispenser, so a
  third party can verify it offline? This is the whole of P4's
  "independent verification" column. If the answer is yes, P4's
  verification strengthens (the response becomes a portable artefact);
  the rest of P4's partial verdict — nothing held at sending time,
  nothing while the query is down — is unaffected. GA-19 makes the
  question executable.
- **Q2** — what can the principal show between receipt and the
  covering seal; is the period length fixed in the core; is there an
  inclusion proof for the open period? This bounds the *duration* of
  P4's held-evidence gap. A fixed short period plus an open-period
  proof would narrow the gap to a bounded wait; without them the gap
  is as long as the keeper's sealing practice. GA-18 makes the
  question executable.

No other verdict in the matrix depends on an unanswered question.
P5's verdict would change only if the authors settle the question
they themselves flagged on 21 Dec — whether the relying party
receives the cancellation — in favour of delivery; the matrix scores
the texts as they stand.

## Separation of specification assessment from implementation results

The matrix has one column for each, and they are never blended:

- The assessment column evaluates **documents**.
- The implementation column reports **one run of Arjun's reference
  model** — a model of the v0.3 description, built by the package
  author, clearly labelled as not GUARDAID and not VITRIXY code.
  20 of 20 original cases pass; GA-18/GA-19 pass against their
  addendum-frozen expectations.
- **GUARDAID itself has not run this package.** The GUARDAID authors
  committed on 21 Dec to run the cases against v0.3 and send results;
  until they do, there are no GUARDAID implementation results to
  report, and none are claimed anywhere in this workstream.
  EVALUATION-TEMPLATE.md is provided so their results — or any other
  implementer's — can be recorded against the same six properties
  without adopting this package's model or formats.

## Freeze rule for new cases

Any new executable case has its expectation written and committed
before its implementation. GA-18 and GA-19 follow that rule:
`EXPECTATIONS-ADDENDUM-GA18-GA19.md` was committed ahead of the code
change that implements them, and the addendum states the frozen
verdicts in the same form as the original EXPECTATIONS.md.
