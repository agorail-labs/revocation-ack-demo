# Six-property evaluation template (implementation-neutral)

For any implementer — including the GUARDAID authors — to record
their own system's results against the six properties of Thomas
Madaras (OAuth list, 21 Dec 2026, 09:57 EST). Fill in one copy per
system and version. Do not edit the property text. Nothing in this
template adopts, or requires, any other document's mechanism.

## Run identification

- System / implementation: …
- Version and source reference (commit, release, draft version): …
- Evaluator and date: …
- Environment (keys, clocks, synthetic or production data): …
- Cases run (package version, if using the guardaid-interop cases): …

## Results per property

| # | Property (verbatim) | Your verdict (supported / partially supported / unsupported / unspecified) | Evidence artefact produced (name the artefact, not the claim) | Who produces it | Who holds it | How a third party verifies it, offline if at all | Cases run and outcome | Known limitations |
|---|---|---|---|---|---|---|---|---|
| 1 | Evidence that authority was originally granted. | | | | | | | |
| 2 | Evidence that a specific action was authorized. | | | | | | | |
| 3 | Evidence that cancellation was requested. | | | | | | | |
| 4 | Evidence that cancellation was received and accepted. | | | | | | | |
| 5 | Evidence that cancellation became effective at the enforcement boundary. | | | | | | | |
| 6 | Evidence that previously issued authorization cannot subsequently be exercised contrary to the applicable cancellation semantics. | | | | | | | |

## Standing caveats (Madaras, verbatim)

"A signed acknowledgement of cancellation does not necessarily
establish that cancellation has been enforced at every relevant
execution boundary. Similarly, a cryptographically sealed record
establishes certain integrity properties but does not, by itself,
establish that all subsequent execution attempts were prevented."

Score Properties 5 and 6 against evidence, not against behaviour:
name the artefact a verifier could check, or record that none is
produced.

## Open questions to answer if your system is GUARDAID v0.3

1. Is the claim-query response signed by the dispenser, so a third
   party can verify it offline?
2. What can the principal show between receipt and the covering
   seal — is the period length fixed in the core, and is there an
   inclusion proof for the open period?

## Divergences

Record any case where your result differs from the expectation you
froze before running, in this section — not by editing the
expectation.
