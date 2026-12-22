# Editor table — six properties, GUARDAID evidence (drop-in)

A short form of the six-property comparison, sized for a future
GUARDAID revision. It scores **evidence**, not behaviour, against
draft-martinez-guardaid-00 plus the authors' v0.3 list answers of
21 Dec 2026. Supporting evaluation material (full matrix with section
citations, case mapping, methodology, and executable cases):
Agorail Labs, `guardaid-interop-v0.3`, permanent commit
https://github.com/agorail-labs/revocation-ack-demo/commit/47e9314f7d2f7b36e86ba8be96628c77e6e025c0
(files `guardaid-interop-v0.3/SIX-PROPERTY-MATRIX.md` and
`SIX-PROPERTY-MATRIX.csv` at that commit).

| # | Property (Madaras) | GUARDAID evidence | Assessment |
|---|---|---|---|
| 1 | Evidence that authority was originally granted. | Signed mandate (§5.3) with its issuer credential chain (§5.1, §8.2), verified by a gate reading (§10.2, §14.1). | Supported |
| 2 | Evidence that a specific action was authorized. | Ticket referencing the exact mandate, registration and action (§5.4, §7.5), carrying the action hash (§6.3). | Supported |
| 3 | Evidence that cancellation was requested. | The §9.5 cancellation itself: `{version, mandate hash-ref, time}`, signed with the mandate key as a COSE_Sign1 payload. | Supported |
| 4 | Evidence that cancellation was received and accepted. | Dispenser record of the cancellation as received, with time of receipt, sealed per period, consulted via the claim query (v0.3 list answers; §11.5 record form). Principal holds evidence only after query and seal; whether the query response is signed, and what can be shown before the seal, are open questions. Note: §11.5's "a single signed response format" appears only in the evidence-on-request extension sentence — it is not tied to the claim query, does not say who signs, and does not answer the signed-response question (refinement added 22 Dec 2026 after Chris Hopley's review; classification unchanged). | Partially supported |
| 5 | Evidence that cancellation became effective at the enforcement boundary. | None produced: the cancellation never travels to the relying party (§9.5); the record shows arrival and cessation of issuance, not that an action was stopped. | Unsupported (stated limit) |
| 6 | Evidence that previously issued authorization cannot subsequently be exercised contrary to the applicable cancellation semantics. | No new tickets after t_stop (§7.4, §7.6) is evidenced in the dispenser log; non-exercise of an already-issued ticket is not — issued tickets remain valid until expiry, at most t_stop + 65 s (§14.2). | Partially supported |

Reference line for the draft: "Six-property evidence comparison and
executable cases: Garg, Agorail Labs, guardaid-interop-v0.3,
https://github.com/agorail-labs/revocation-ack-demo/commit/47e9314f7d2f7b36e86ba8be96628c77e6e025c0
(specification-level assessment; implementation results are from the
author's reference model only — GUARDAID has not run the package)."
