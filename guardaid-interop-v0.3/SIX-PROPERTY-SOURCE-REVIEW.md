# Source review — where each mechanism's evidence begins and ends

Workstream 2, 2026-12-21. Author of the evaluation package: Arjun Garg.
Hosted by Agorail Labs. This review is specification-level only. It makes
no claim about any implementation, and in particular no claim that
GUARDAID has run Arjun's package: there is no evidence of that.

## Sources actually read

- GUARDAID: draft-martinez-guardaid-00 (11 Dec 2026, F. A. Martinez,
  VITRIXY), full text via the IETF datatracker. The draft states on its
  face that it "reproduces the text of GUARDAID core version 0.2". There
  is **no published v0.3 draft text**; every "v0.3" statement below is
  grounded instead in the GUARDAID authors' OAuth list answers of
  21 Dec 2026, as recorded in the existing package's EXPECTATIONS.md.
  That distinction is load-bearing for Properties 4–6.
- GNA: draft-madaras-guardsuite-gna-00 (2 Dec 2025, Madaras & Estis),
  full text via datatracker HTML. Expired 2 Jun 2026. Datatracker shows
  only the -00 revision; -01 revisions were announced on the list but,
  as of this check (21 Dec 2026), **no -01 is posted** on the
  datatracker doc page for either Madaras draft.
- PRE-RCT: draft-madaras-preauth-receipts-00 (3 Dec 2025, Madaras &
  Estis), full text via the IETF archive HTML. Expired 6 Jun 2026. The
  -00 text is four pages and carries **no numbered sections**; its
  verification list is an unnumbered "Verifiers SHOULD" list.
- Revocation-acknowledgement: draft-garg-oauth-revocation-acknowledgement-04
  (20 Dec 2026), published text read in full from the local publication
  folder.
- Thomas Madaras's six properties and caveats: OAuth list, 21 Dec 2026,
  09:57 EST (coordinator-verified verbatim text, used as the source
  definition in the matrix).
- Thomas's follow-up, 21 Dec 2026, 11:06 EST; Chris Hopley's
  interpretation, 21 Dec 2026, 07:50 PST, and his two open questions,
  21 Dec 2026, 04:57 PST (coordinator-supplied source facts).
- GUARDAID authors' latest message, 21 Dec 2026, 16:57 UTC (Napoli /
  signed Martinez): the six-property table has **already been added to
  their draft**; whether the relying party receives the cancellation or
  it stays a stated limit is still being settled; v0.3 publication is
  pending WG questions on the table. Everything in this workstream is
  therefore supporting evaluation material for a table that now exists
  in their draft, not a proposal of a new table.

## GUARDAID (draft-martinez-guardaid-00 + v0.3 list answers)

Evidence begins:

- §5.1/§8.2: an issuer credential attests the principal was verified and
  is entitled; §8.1 the issuer's public key is carried in every
  credential (field 13), so a gate verifies without fetching.
- §5.3 + §9.2: the mandate is signed by the principal's signing
  application, which "signs exactly the bytes it displayed"; the mandate
  declares the actions, balance, expiry and stop mode.
- §5.4/§7.5: a ticket references "the exact mandate, registration and
  action it is issued for", is issued per action, expires at most 60 s
  after issuance and never outlives what it depends on.
- §10.2 (gate procedure) steps 2–8 and §14.1: a valid reading "proves
  that every piece was signed by the keys it names, that the chain is
  complete, that everything was in force at the reading time, and that
  the action is one the mandate declares."
- §9.5: a cancellation `{1 => core version, 2 => hash-ref of the mandate
  cancelled, 3 => epoch-time}`, signed with the same key that signed the
  mandate, carried as a COSE_Sign1 payload; "The dispenser MUST verify
  the signature against the mandate's signer before acting on it
  (§7.6)."
- §7.4/§7.6: before issuing, the dispenser checks the mission has not
  been cancelled; on cancellation it MUST stop issuing at once (stop
  mode 1) or at the next registered cut point, never later than the
  maximum wait (mode 2).
- §11.5: a **service** record — note "A service MAY keep a record" — is
  append-only, carries no chain field, is closed per period by a signed
  period seal fixing a Merkle root, entry count and reading context;
  an entry "is proven with its inclusion proof against the sealed
  root"; without an external time anchor "it proves order and
  membership" only; "two different seals for the same period, signed by
  that key, are evidence against the service". §13 record-verification
  cases mirror this.
- §11.3: the service executes each ticket once, counts tickets executed
  per mandate and stops at the balance (§14.2).

Evidentiary boundary ends:

- §9.5, verbatim in substance: "A cancellation never travels to the
  relying party: the dispenser stops issuing tickets, and that is
  enough." No artefact carrying the cancellation, or its effect,
  reaches the enforcement boundary (the relying party / service).
- §7.6/§14.2: "Tickets already issued remain valid until they expire";
  the border is at most the 60 s ticket window + 5 s tolerance = 65 s
  after t_stop. Exercise of an already-issued ticket inside that window
  is by design, not a defect.
- §11.5: the record specified in -00 is the **service's** record of
  packages it read and admitted. A **dispenser** log containing
  "cancellation received" entries, and the **claim query** through which
  a principal consults it, appear only in the v0.3 list answers
  (answer 8 and the 11:00 UTC message of 21 Dec), not in the -00 text.
  Evidence levels 2–3 and "evidence on request" are an extension,
  "not yet published" (§1.2, §11.5).
- §7.7: nothing in a package proves the dispenser is a verifier (the
  agent's single exit); containment — that no action bypassed the
  dispenser — is outside this specification.
- §14.1: a valid reading does not prove the action is a good idea, that
  the principal read the screen, or that the principal approved freely.

## GNA (draft-madaras-guardsuite-gna-00)

Evidence begins:

- §3: a Receipt is "a non-repudiable, tamper-evident record created by
  the Authorization Service that binds the Action, the applied policy,
  and the approver Decisions"; an Execution Token "proves an Action was
  authorized and MAY now be executed".
- §4: PEP/PDP architecture; the six-step flow ends "6. The PEP
  validates the Execution Token and either allows or blocks execution
  of the Action in the Requesting System." Step 5: the PDP aggregates
  Decisions, creates a Receipt, and issues an AUTH-RESULT containing an
  Execution Token if approved.
- §6.3: AUTH-DECISION carries approver identity, timestamp, and a
  digital signature over the decision and key context.
- §6.4 (AUTH-RESULT): result APPROVED/DENIED, the execution_token
  "the PEP can validate prior to executing the Action", and expiry,
  "Time after which the token is no longer valid".
- §6.5: the Receipt SHOULD carry receipt_id, action_hash, policy_hash,
  approver identities, decision summary, timestamp and a signature; it
  "is not normally transmitted inline to RS or UA" and is persisted to
  a logging or ledger system.

Evidentiary boundary ends:

- GNA is pre-execution authorization only. A full-text read finds **no
  cancellation, revocation, or withdrawal mechanism of any kind**, and
  no message by which an already-issued execution token is disabled.
- §8 (Security Considerations) addresses enforcement-point bypass in
  exactly one bullet: implementers MUST consider "Hardening of PEPs
  and PDP against bypass or tampering", plus PDP availability
  (fail-open vs fail-closed). It specifies no evidence that hardening
  held in a given case.
- Abstract fields only: "Concrete encodings … are left to profiles and
  future documents" (§6 preamble).

## PRE-RCT (draft-madaras-preauth-receipts-00)

Evidence begins:

- The receipt is a structured, signed, attestation-aware object
  recording a pre-execution authorization decision; it binds action
  parameters, policy state, approver identities and optional
  attestation evidence.
- Required fields MUST include receipt_id, action_hash, policy_hash,
  approver_identities, approver_signatures, timestamp,
  execution_token, hae_masking_profile_id and hae_attestation_token;
  the receipt MUST be integrity-protected and cryptographically signed.
- Verification (unnumbered "Verifiers SHOULD" list): validate
  structural integrity; verify all digital signatures; recompute and
  compare action_hash and policy_hash; validate attestation tokens if
  present; enforce timestamp bounds and replay protection.

Evidentiary boundary ends:

- PRE-RCT records authorization (or denial) **at the moment of
  authorization**. A full-text read finds no cancellation or revocation
  receipt type, no field for a later change of state, and no procedure
  by which a receipt is superseded.
- Its own security text: it "improves auditability and tamper-evidence
  but does not prevent collusion, coercion, or compromise below the
  firmware root of trust."

## Revocation-acknowledgement -04 (draft-garg-oauth-revocation-acknowledgement-04)

Evidence begins and ends, deliberately, at receipt:

- §3 R1–R8: a signed acknowledgement by the receiving server, verifiable
  by a third party from published keys without contacting the revoking
  party (R1); naming the token only by hash (R2/R3), never the token;
  no end-user identifier (R4); a request-unique identifier (R5); the
  received time identified as such and no other time describing the
  revocation (R6); issued uniformly whether or not the token was valid
  (R8).
- §3 R7 and §10, verbatim in substance: the acknowledgement "MUST NOT
  state or imply that the token was valid or active, that it has been
  revoked, or that any other party has learned of the revocation"; "A
  verifier MUST NOT treat it as showing that the authority had ended at
  the received time."
- §4 R9–R11: effect is a separate, later statement carrying an
  effective time, joined to the acknowledgement by the same token hash
  (and, where the same server issues it, the request identifier), with
  effective time kept distinct from received time. -04 specifies the
  joining requirements; it does not itself produce the later statement.

Mapping to the six properties: revocation-ack -04 speaks directly to
Property 3 (evidence a cancellation/revocation was requested) and
Property 4 (evidence it was received and accepted — in its narrowed
form: received, with receipt time, in a requester-held signed artefact).
It expressly does **not** speak to Property 5 or 6; §4 is the bridge it
offers toward them, not evidence of them.

## Verification of Chris Hopley's interpretation (21 Dec, 07:50 PST)

Verdict: **substantially correct against the texts, with two precision
flags and one framing flag.** Point by point:

1. "P1/P2 sit with the mandate and ticket (signed mandate states
   authority; ticket binds one action)." — **Correct for GUARDAID.**
   §5.3/§9.2 (signed mandate declaring actions), §5.4/§7.5 (ticket
   references the exact mandate, registration and action; one ticket
   per action), §6.3 (action hash in the ticket), §10.2/§14.1.
   Precision note: P1 evidence is the mandate **plus** its credential
   chain (§5.1, §8.2, gate steps 6–8); the mandate alone does not
   establish that authority was "originally granted" by an entitled
   issuer.
2. "P3 = the signed cancellation itself." — **Correct.** §9.5:
   COSE_Sign1 payload signed with the mandate key, naming the mandate
   by hash-ref and the time.
3. "P4 = dispenser's record of the cancellation as received, with time
   of receipt, sealed per period, read through the claim query." —
   **Correct as a description of v0.3 as described on the list; not
   found in the published -00 text.** In -00, §11.5 specifies a
   *service* record ("A service MAY keep a record"), sealed with the
   *service's* key. The dispenser log with "cancellation received"
   entries and the claim query are v0.3 list material (answer 8;
   11:00 UTC message). Anyone citing §11.5 for the dispenser record is
   citing the service-record form that v0.3 applies by analogy — which
   is how the authors themselves present it, but the -00 text does not
   say it. This is a sourcing flag, not a disagreement with Chris's
   substance.
4. "P5 = where the record stops — shows cancellation arrived and from
   when no tickets were issued, does NOT show an action was stopped;
   cancellation does not travel to the relying party; a ticket issued
   before it arrived still runs." — **Correct, and it is the spec's own
   stated design**: §9.5 ("never travels to the relying party … and
   that is enough"), §7.6/§14.2 (issued tickets remain valid; 65 s
   border).
5. "P6 = same limit — record shows no ticket issued after recorded
   receipt, not that an issued ticket was disabled." — **Correct as to
   the record.** One addition Chris does not make: GUARDAID's
   *semantics* (not its evidence) do bound later exercise — after
   t_stop + 65 s no already-issued ticket remains readable, and §11.3
   obliges the service to execute once and stop at the balance. What is
   missing is *evidence* of non-exercise of an issued ticket, not a
   mechanism bounding it. The matrix scores P6 partially supported for
   exactly this split.
6. "On GNA/PRE-RCT: neither mentions cancellation or revocation;
   pre-execution authorization; speak mainly to P2." — **Correct.**
   Full-text reads of both -00 drafts confirm no cancellation or
   revocation mechanism in either; both produce their evidence at
   authorization time, which is Property 2 territory (with PRE-RCT
   also evidencing Property 1's grant decision in its own model).

No place was found where Chris misreads a document's substance. The
two precision flags are: (a) the §11.5 sourcing point in item 3 above;
(b) P1 needs the credential chain, not the mandate alone.

## Verification of Thomas's follow-up characterisations (21 Dec, 11:06 EST)

- "GNA-00 §4 defines PEP/PDP with step 6 enforcement-point validation
  of the execution token" — **correct** (§4, flow step 6).
- "§6.4 execution-token validation/expiration" — **correct in
  substance, imprecise in label**: §6.4 is AUTH-RESULT; it carries the
  execution_token and its expiry. The validation duty itself sits in
  §4 step 6 and the §3 definition, not in §6.4.
- "§8 enforcement-point bypass/tampering" — **correct but thin**: §8
  contains one MUST-consider bullet on hardening PEPs/PDP against
  bypass or tampering; it is a consideration, not a mechanism or an
  evidence requirement.
- "PRE-RCT-00 provides the authorization evidence structure +
  verification requirements" — **correct** (required fields; the
  "Verifiers SHOULD" list), noting -00 has no numbered sections to
  cite.
- Thomas's agreement that GNA/PRE-RCT "do not by themselves establish
  effective cancellation of an already-issued authorization" is, on
  these texts, **exactly right**: neither document contains a
  cancellation mechanism at all.

## The two open questions (Chris, 21 Dec, 04:57 PST) — status

Unanswered as of the latest mail in scope (21 Dec, 16:57 UTC):

- Q1: Is the claim-query response signed by the dispenser, so a third
  party can verify it offline?
- Q2: What can the principal show between receipt and the covering
  seal — is the period length fixed in the core, and is there an
  inclusion proof for the open period?

Both bear directly on Property 4's independent-verification column and
are flagged in the matrix and methodology wherever they move a verdict.

## Addendum (22 Dec 2026) — §11.5 "a single signed response format" and Chris Hopley's assessment

**Determination on §11.5.** The phrase appears only in the evidence-on-request extension sentence in §11.5 (quoted in SIX-PROPERTY-MATRIX.md, Citation refinement note). It merely identifies a possible, unpublished extension. It does not establish claim-query response signing, is not tied to the claim query, and does not identify a signer. Q1 therefore remains open; GA-19's PARTIALLY SATISFIES verdict and P4's Partially supported classification stand unchanged.

**Chris Hopley's assessment (21 Dec 2026, 18:49 UTC).** He read the matrix and this source review at commit 47e9314, agreed with all six classifications, found no misreading of -00, agreed with both precision corrections in the verification above, supported GA-18/GA-19, and proposed the §11.5 refinement. He explicitly stated he has **not** executed the cases and that his table is read from the text, not from an implementation. Classification: public technical agreement only — not independent execution, endorsement, or adoption. Archive URL: pending.
