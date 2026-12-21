# GUARDAID interoperability test package — frozen expectations

Package: `guardaid-interop-v0.3` · Version: **guardaid-interop-v0.3.0**
Author: Arjun Garg · Hosted by Agorail Labs (https://agorail.org)
Frozen: 2026-12-21T12:26Z — **this file and `cases.json` were committed
before any evaluator or model code in this package was written.** The git
history of this branch is the timestamp: the expectations commit precedes
the implementation commit. No expectation below was changed after the
reference-model run; divergences, if any, are recorded in the run report,
not by editing this file.

## What is being tested, and against what sources

Whether GUARDAID's *existing* cancellation-evidence mechanism can satisfy
the evidence properties that draft-garg-oauth-revocation-acknowledgement-04
separates — **without any additional signed receipt**. These tests are not
designed to favour that draft. Where GUARDAID's mechanism satisfies a
property, the frozen expectation says so, in those words.

Sources, in order of authority for "v0.3":

1. Fabiana A. Martínez's list answers of 21 Dec 2026 (sent from Ornella
   Napoli's account, signed Fabiana A. Martinez, VITRIXY):
   - "answers on the open points" (02:54 UTC) — answers 1–10;
   - "correction to answers 2, 7 and 9" (03:20 UTC) — the component that
     receives and records cancellations is the **dispenser**, not the
     service; the service never receives a cancellation;
   - "acknowledgement of cancellation" (11:00 UTC) — v0.3 has **no
     separate signed acknowledgement**; the dispenser keeps the
     cancellation as received, with the time of receipt, sealed per
     period, and the principal can consult that record through the
     **claim query**; example: cancel at 10:00:00 UTC, record shows
     received 10:00:02 UTC, no tickets issued for that grant from then on;
     the record does not show an action was stopped, because a ticket
     issued before arrival still runs;
   - "acknowledgement of cancellation" (11:05 UTC, also the public list
     message archived at
     https://mailarchive.ietf.org/arch/msg/oauth/bOhzuWhT3HCFQVEJgvTcwdrK9zs)
     — "Could you send the test cases, or the location where they are
     published? We will run them against version 0.3 and send you the
     results."
2. draft-martinez-guardaid-00 (the published draft; it reproduces core
   v0.2 — **no v0.3 draft text is published on the datatracker as of
   21 Dec 2026**, so v0.3 deltas rest on source 1): §5/§9.5 cancellation
   structure `{1: version, 2: hash-ref of mandate, 3: epoch-time}` signed
   with the mandate key as a COSE_Sign1 payload; §7.4 dispenser MUST check
   the mission has not been cancelled before issuing; §7.6 dispenser MUST
   stop issuing at once (stop mode 1) or at the registered cut point
   (mode 2), tickets already issued remain valid, border at most
   60 s + 5 s = 65 s; §9.5 dispenser MUST verify the cancellation
   signature against the mandate's signer, and a cancellation never
   travels to the relying party; §11.3 service counts tickets per mandate,
   stops at the balance, and signs execution results naming the mandate;
   §11.5 record: append-only, entries carry no chain field, periods closed
   by a signed period seal fixing a Merkle root (leaf
   `H(0x00‖entry)`, node `H(0x01‖left‖right)`, odd node promoted), an entry
   is proven by inclusion proof against the sealed root, without an
   external time anchor the record proves order and membership only, and
   two different seals for one period are evidence against the keeper;
   §13.2 dispenser cases (request after valid cancellation: no ticket;
   three tickets: sequence 1, 2, 3); §13 record-verification cases
   (inclusion verifies; entry modified after sealing does not verify;
   recomputed seal for a closed period is refused); §14.2 time-to-stop.
   Answer 8 (v0.3) applies the same sealed-period model to the *dispenser*
   log: entries in arrival order, type ∈ {ticket issued, cancellation
   received, unprocessed request}, ticket id, grant reference, UTC time,
   action hash, and for cancellations the raw package; no chain field;
   the last seal is the citable head.

## Neutrality rule

Each case states (a) the evidence property, (b) what GUARDAID's mechanism
as described above is expected to do, with a frozen verdict of
SATISFIES / PARTIALLY SATISFIES / DOES NOT SATISFY / NOT SPECIFIED IN
v0.3 for that property, and (c) what the executable check asserts against
the reference model. A "satisfies" verdict is a pass for GUARDAID, not
for the revocation-acknowledgement draft. The one property a separate
requester-held receipt would add — evidence in the requester's hands at
the moment of the request, before any query — is tested as GA-03/GA-08
and is expected, on the sources above, to be only partially satisfied /
not satisfied at that moment. Everything else is expected to be
satisfied by GUARDAID's own mechanism.

## Pinned inputs (see cases.json for the machine-readable form)

- Principal (mandate) Ed25519 seed: hex `01`×32. Dispenser seal seed:
  hex `02`×32. Attacker seed: hex `03`×32. (Synthetic test keys only.)
- Mandate: canonical JSON
  `{"actions":["pay:invoice"],"balance":3,"expiry":2000,"grant_ref":"grant-001","principal":"principal-pseudonym-svc1","stop_mode":1}`
  mandate_ref = SHA-256 of those bytes.
- Clock is injected, integer UTC seconds. Cancellation signed at
  t=1000, received by the dispenser at t=1002 (mirroring Fabiana's
  10:00:00 / 10:00:02 example, transposed). Ticket T1 issued at t=990
  (before cancellation). Period 1 seals at t=1010.
- All data is synthetic. The reference model is a *model* of the v0.3
  description, not GUARDAID, not VITRIXY code, and not a conformance
  claim about any real implementation.

## Cases and frozen expectations

### (i) Request receipt vs cancellation effect
- **GA-01 Receipt proves arrival, not effect.** Property: evidence of a
  cancellation distinguishes *received at* from *took effect / action
  stopped*. GUARDAID verdict: **SATISFIES** (answer 6: receipt "proves
  when the cancellation arrived, not that it took effect"). Expect: the
  sealed record entry states received_at=1002 and nothing in it asserts
  that any action was stopped; a verifier reading only the entry must
  classify effect as NOT ATTESTED.
- **GA-02 Completed action is not undone.** GUARDAID verdict:
  **SATISFIES** (answer 6; corrected answer 9). Expect: an action
  completed at t=995 stays completed after the cancellation; the record
  shows no reversal.

### (ii) Requester-held evidence vs evidence only through the issuer
- **GA-03 Evidence in the principal's hands.** Property: after a
  successful claim query and export, the principal holds evidence it can
  present later without the dispenser. GUARDAID verdict: **PARTIALLY
  SATISFIES** — nothing is held at sending time; evidence becomes held
  only after the claim query returns the sealed entry and its inclusion
  proof. Expect: before any query, held_evidence = none; after export,
  held_evidence verifies offline (see GA-05).
- **GA-04 No evidence without the dispenser's record.** Expect: if the
  cancellation never reached the dispenser, the claim query returns no
  entry and the principal holds no proof of receipt — exactly the case
  Fabiana's 11:00 message identifies ("if the cancellation itself never
  reached the dispenser, the principal is in exactly the same position:
  no proof"). GUARDAID verdict on held proof in this case: **DOES NOT
  SATISFY** (and, neutrally, a receipt for a request that never arrived
  could not exist either; the test records the shared limit, it does not
  score it against GUARDAID alone).

### (iii) Independent verification of exported sealed records
- **GA-05 Inclusion proof verifies independently.** GUARDAID verdict:
  **SATISFIES** (§11.5 / answer 8; §13 record cases). Expect: a verifier
  with only the exported entry, its inclusion proof, the sealed root and
  the dispenser's public seal key verifies membership and the seal, with
  no call to the dispenser.
- **GA-06 Tampered entry fails.** Negative control. Expect: changing the
  entry's received_at from 1002 to 1000 after sealing makes the inclusion
  proof fail against the sealed root.

### (iv) Lost responses and unavailable claim queries
- **GA-07 Lost response, re-query recovers the same fact.** Expect: the
  response to the original cancellation is dropped; a later claim query
  returns the same entry with received_at=1002 (not the re-query time).
  GUARDAID verdict: **SATISFIES**, on the record described in answer 8.
- **GA-08 Claim query unavailable.** Expect: with the query channel down,
  the principal's evidence state is UNKNOWN — the verifier must not infer
  either "received" or "not received", and must not infer effect.
  GUARDAID verdict for held evidence at that moment: **DOES NOT
  SATISFY** (this is the gap a requester-held artefact would fill; the
  test asserts the honest UNKNOWN, not a fabricated answer).

### (v) Binding evidence to the cancellation actually presented
- **GA-09 Swapped mandate.** Expect: an entry/proof for mandate A
  presented as evidence about mandate B fails — the cancellation and the
  log entry carry the mandate hash (§9.5 field 2; answer 8 grant
  reference), and the check binds to the presented cancellation's hash.
- **GA-10 Altered raw package.** Negative control. Expect: altering one
  byte of the raw cancellation package stored for a cancellation entry
  breaks either its signature verification or its inclusion proof.

### (vi) Previously issued tickets vs cessation of new issuance
- **GA-11 Ticket issued before cancellation still runs.** GUARDAID
  verdict: **SATISFIES** (§7.6; corrected answer 9). Expect: T1 (issued
  t=990) is executed by the service after the cancellation, within the
  65 s border, and the signed execution result names the same mandate
  hash.
- **GA-12 No new ticket after cancellation.** GUARDAID verdict:
  **SATISFIES** (§7.4, §13.2). Expect: a ticket request at t=1005 for the
  cancelled grant issues no ticket, and the log gains no "ticket issued"
  entry for that grant after the cancellation entry.

### (vii) Refused and unauthorized cancellations
- **GA-13 Cancellation signed by a non-mandate key.** GUARDAID verdict:
  **SATISFIES** (§9.5: only the mandate key can sign a cancellation;
  answer on Test 5, 15 Dec). Expect: not processed, issuance does not
  stop, and the request is logged as type `unprocessed request`.
- **GA-14 Cancellation missing the grant/mandate reference.** GUARDAID
  verdict: **SATISFIES** (corrected answer 7). Expect: the dispenser
  records the package exactly as received, does not process it, and the
  refusal record states the real reason, listing what was present and
  what was missing; that record is itself in the sealed log.

### (viii) Privacy and disclosure boundaries
- **GA-15 Claim query is not an oracle for other grants.** v0.3 verdict:
  **NOT SPECIFIED IN v0.3** (claim-query authentication and error shape
  are not described in the sources). Expect (property, model result
  only): a query authenticated as a different principal for grant-001
  returns the same shape as a query for a non-existent grant, disclosing
  neither the entry nor its existence.
- **GA-16 Export discloses only the queried grant's entry.** v0.3
  verdict: **NOT SPECIFIED IN v0.3** (no export format is described).
  Expect (property, model result only): the export contains the one
  entry, its proof, the period seal and the per-service pseudonym, and
  no other grant's entries, no cross-service identifier, and no ticket
  or action content beyond the action hash already in the entry
  (answer 8 field list).

### Controls
- **PC-01 Positive control — valid end-to-end flow.** Mandate issued,
  ticket issued and executed, valid cancellation recorded and sealed,
  claim query returns the entry. Every step must succeed; if PC-01 fails
  the run is invalid, not a GUARDAID result.
- **NC-01 Negative control — seal signed by the wrong key** must fail
  verification. **NC-02 Negative control — a period seal recomputed
  after the period closed** is refused (§13 record cases). **GA-17 Two
  different seals for the same period**, both signed by the keeper's
  key, both verify, and together are flagged as evidence against the
  keeper (§11.5) — the model must surface this, not hide it.

## Reproduction (exact commands, from the repository root)

```sh
python3 -m venv .venv && .venv/bin/pip install pytest
PYTHONPATH=guardaid-interop-v0.3/src .venv/bin/python -m pytest guardaid-interop-v0.3/tests -q
PYTHONPATH=guardaid-interop-v0.3/src .venv/bin/python guardaid-interop-v0.3/tests/run_cases.py --out guardaid-interop-v0.3/results/run-report-reference-model.json
```

The model uses only the Python 3.11+ standard library (Ed25519 is the
RFC 8032 reference construction over hashlib, so verification is real
public-key verification with no third-party dependency).

## Run-report template

`RUN-REPORT-TEMPLATE.md` in this directory is implementation-neutral:
Fabiana / VITRIXY (or any implementer) can fill it in with results from
GUARDAID v0.3 itself without adopting this package's model, formats or
the revocation-acknowledgement draft.
