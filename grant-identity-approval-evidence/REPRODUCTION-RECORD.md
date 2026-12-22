# External reproduction record — grant-identity approval-evidence evaluation

Status: Published 22 December 2026 on branch `grant-identity-reproduction-record`
in agorail-labs/revocation-ack-demo, under Arjun Garg's explicit
repository-execution approval of the same date. Neutral factual record;
minimal quotation.

## Original artifact
- Evaluation: `grant-identity-approval-evidence/` (EXPECTATIONS.md,
  grant_evidence.py, run_tests.py, RUN-REPORT.md) — synthetic, author-run.
- Author: Arjun Garg.
- Expectations frozen at commit 51842114303f1d7dac1489694f7aa7cfc633e74f
  (EXPECTATIONS.md only, committed before the implementation).
- Implementation + author-run report at commit
  ba205b51b4d11226a49cc3ea5285e5bbf9fe46ff: 23/23 checks passed in the
  author run (histories H1–H8, H8 split a/b, plus controls C1–C3).

## External report
- Reviewer: Iman Schrock. Publicly stated affiliation in the report:
  "EMILIA Protocol" (message signature; From team@emiliaprotocol.ai).
  The EMILIA -00 draft lists "EMILIA Protocol, Inc." No further
  affiliation is stated in the report.
- Report: OAuth WG mailing list, 21 December 2026 22:36 -0800, subject
  "Re: Grant identifier for delegated grants, after the actor profile
  adoption call", Message-ID
  CAOfgHgryV3FfQ1odBw1X40en7W9oms3KOsuerWe_Fk+D0E2p0Q@mail.gmail.com.
  A permanent mailarchive URL for this message had not been located as of
  publication on 22 December 2026 — recorded as PENDING; this record will
  be updated when one is verified.
- Reported scope, in her words: "I reran all 23 checks at ba205b5 and
  they passed." That is the whole of the reported execution: the 23
  checks of the suite at commit ba205b5, reported as passing.
- A second message in the same thread (21 Dec 2026 22:46 -0800,
  Message-ID CAOfgHgp-ijcRNwh6r-AnY1iEBSyWPC-MF4JTCWkDG=djqthKtQ@mail.gmail.com)
  addresses the lost-response / operation-identifier case.

## Her technical observations (as reported)
1. Support for the conditional MUST: where evidence claims approval of
   specific terms, it must bind the issuer and grant identifier to those
   terms or to an immutable revision that unambiguously identifies them
   (her proposed wording for the common section).
2. Prior-art pointer: EMILIA authorization receipts -00 (9 June 2026)
   §4 specifies the analogous rule for policies — a signature under one
   policy hash must not satisfy a requirement under another, even for
   the same policy ID — and §§4/11.3 address faithful rendering of what
   is signed. She also pointed to her 11 November 2026 OAuth list
   message: https://mailarchive.ietf.org/arch/msg/oauth/bkPyMtzoqpZhgI1RuttdKJ9RZNE/
3. Proposed H2 extension: add one decision to history H2 — after the
   grant narrows to read-only, can the agent pay EUR 50? The amount is
   below both caps, but the answer is no: the earlier approval still
   verifies; the current grant no longer permits payment.
4. Operation-identifier case (second message): for a lost response,
   only evidence tied to the individual operation resolves its outcome;
   she cites EMILIA -09 §7 (operation ID mandatory for a lifecycle
   extension covering a material attempt) and proposes an identical-pair
   test differing only in operation IDs.

## Resulting improvements prompted by the report
- The common-section text is being revised toward the conditional MUST
  she supported (from SHOULD), with her wording considered.
- EMILIA prior art is now cited explicitly (see the related-work note
  accompanying this record).
- The H2 decision she proposed, and the operation-ID pair, were recorded
  as proposed extensions; they are not part of the frozen suite at
  ba205b5. They have since been implemented as a separate corrected
  module (`payment-binding/` on branch
  `grant-identity-payment-binding-corrections`, revised expectations
  frozen 22 December 2026 before implementation). Her reproduction
  covers the ba205b5 baseline only; it does not extend to that module,
  and no part of this record should be read as her having run it.

## Limitations — what this record does NOT establish
- Her report does not state her methodology (clean clone or otherwise),
  environment, or exact commands; none is inferred here.
- This is an external execution report of the author's synthetic suite.
  It is not an independent implementation, not an interoperability test
  between two implementations, not production adoption, and not
  validation of any claim beyond the 23 synthetic checks at ba205b5.
- Nothing in the report speaks to AI assistance or its absence; no claim
  either way is made.
- The author's own rerun in the publishing session is recorded
  separately in the run report; it is not part of this external record.
