# Methodology

## The six properties (Thomas Madaras, verbatim)

1. Evidence that authority was originally granted.
2. Evidence that a specific action was authorized.
3. Evidence that cancellation was requested.
4. Evidence that cancellation was received and accepted.
5. Evidence that cancellation became effective at the enforcement boundary.
6. Evidence that previously issued authorization cannot subsequently be exercised contrary to the applicable cancellation semantics.

Standing caveats (Madaras): a signed acknowledgement of cancellation does not
necessarily establish enforcement at every execution boundary; a sealed record
establishes integrity properties but does not, by itself, establish that all
subsequent execution attempts were prevented.

## Per-property record (required fields)

For each property, record: (1) the evidence artefact (name it, or record that
none is produced); (2) **evidence-producing party**; (3) **evidence holder**;
(4) **verifier** — who can check it, and whether offline; (5) the
**authorization boundary** and the **enforcement boundary** the artefact
reaches, and where it stops; (6) whether the result is **specification-level**
(read from the text) or **implementation-level** (produced by a run) — never
blend the two in one verdict; (7) **evidence availability** — is the artefact
published, list-described only, or an unpublished extension?; (8)
**independent verification** — can a party other than the producer/holder
verify it from published keys/artefacts alone?

## Classifications

- **Supported** — the spec, as published, produces independently verifiable evidence of the property.
- **Partially supported** — evidence covers part of the property, or only under conditions the spec leaves open; state which part/condition.
- **Unsupported** — the spec produces no evidence of the property. Always qualify: *by design / stated limit* or *no provision*, and state whether the property is inside the spec's intended scope.
- **Not specified** — the available public text does not specify the mechanism at all.
- **Not applicable / outside intended scope** — the property is not one the spec sets out to address; recording this is not a defect finding.

Distinguish at all times: intentionally excluded capability ≠ defect.

## Uncertainty

Record open questions explicitly (e.g. GUARDAID Q1 signed claim-query
response, Q2 pre-seal evidence), state which verdict each question could move
and which it cannot, and never let a participant's agreement change an
executable outcome — only the specification text can move a classification.

## Reproducible evaluator instructions

1. Read the full published text of the exact revision being evaluated; record title, revision, date, and source URL.
2. Freeze the property definitions and your expected verdicts **before** writing or running any executable case (freeze-before-implementation).
3. For each property, fill every field in TEMPLATE.md from cited sections; a verdict without a section citation is not recorded.
4. Label any list/email material as list material; never silently promote it to draft text.
5. If you build executable cases, keep specification-level verdicts and implementation-level results in separate columns/files, name whose implementation ran, and preserve controls (positive, negative/tamper, and limit-recording cases).
6. Report counts honestly: property cases vs controls, and the verdict tally, separately (cf. the GUARDAID package: 20 cases = 17 property + 3 controls, 12/1/2/2; 22/22 with GA-18/GA-19 against Arjun's reference model only).
7. Publish additively with an immutable commit link; never rewrite history.
