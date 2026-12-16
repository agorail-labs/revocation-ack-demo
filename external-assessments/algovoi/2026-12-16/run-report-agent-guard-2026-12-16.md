# Run report: revocation acknowledgement interop scenarios

Copy this file, rename it (e.g. `run-report-<system>-<date>.md`), and fill
it in. Every field is optional except the per-case outcomes; identifying
information may be omitted or given under a project name.

This template is implementation-neutral. It does **not** require adopting
the reference implementation in this repository, its message format, or its
candidate profile: map the roles onto your own system, run the cases against
your own revocation intake, and report what a verifier could and could not
observe. A report that records a *disagreement* with a scenario's expected
semantics is as valuable as one that records a pass; use the
semantic-objections section.

The scenarios themselves are in `revocation-ack-interop-synthetic.json`
(cases IA-T1 … IA-T8). They are semantic scenarios, not an executed
conformance suite; this report is where an actual run gets recorded.

---

## Reporter

- System / implementation (name and version, or project pseudonym): AlgoVoi
  agent-guard, live checkout at commit `9bcf1d1357a98fdb6e4c616c832cec80d2623e8f`
  (2026-11-29). Executor-side admission control for delegated agent payments.
- Reporter (name or handle, optional): Chris Hopley (AlgoVoi)
- Date of run: 2026-12-16
- Contact for follow-up (optional): none
- Link to this report's canonical location (if published): not published;
  available on request.

## Role mapping

How the scenario roles map onto your system (one system may fill several):

- Requester: **not filled.** Local model; the human signs the envelope locally
  and there is no remote request surface.
- Receiver: **not filled.** The guard emits no acknowledgement at all; it is
  executor-side admission control, not a revocation receiver.
- Executor: **filled.** `Guard.decide()` is executor-side admission control:
  mandate verification, human countersign, per-charge cap, hash-chained ledger.
- Verifier (who checked the artifacts, and from what material: published
  keys, recomputation, logs): **filled.** Offline recomputation
  (`verify_decision`, `verify_chain`, `verify_approval`) from the envelope's
  embedded `human_pub`, the receipt and the ledger snapshot. No mediator
  signature is used or required.

## Environment and assumptions

- Deployment shape (single service / distributed; which components hold which
  role): single local process. The guard pins the envelope (`kid`,
  `human_pub`, `payer`); the ledger is a local JSONL file with a hash chain and
  a lock file.
- **Clock sources**: the guard uses the system wall clock
  (`datetime.now(timezone.utc)`) for mandate validity and the receipt's
  `issued_at`; the ledger orders by sequence number, so ordering is causal /
  sequential, not clock-based. There is no shared clock between hosts. Because
  `issued_at` is the live wall clock at mint time, receipt hashes differ
  between runs; the run output, not a fixed hash, is the evidence.
- Key publication / discovery used by the verifier: none external. Offline
  verification recomputes from the `human_pub` embedded in the envelope /
  receipt; there is no key directory.
- Documented policy choices the run relied on (link or quote):
  - Unauthorised / refused requests (IA-T5): error-and-no-receipt.
    `set_envelope()` raises on a differing `kid` / `human_pub` / `payer`
    ("envelope swap refused: different human key or payer"); no receipt is
    emitted. Not a uniform received-only response.
  - Identical-retry behaviour (IA-T6): the ledger refuses a duplicate
    `charge_id` ("replay: charge_id … already committed") and `decide()`
    returns DENY with reason `policy: replay`.
  - Signing-failure behaviour (IA-T7 run B): the guard holds no signing key, so
    there is no signing-failure path on the executor side. A ledger fault
    (lock held) yields a fail-closed DENY (see IA-T7).
  - Key-rotation / retired-key retention: human-authority key rotation (a
    differing `kid` / `human_pub`) is refused by `set_envelope()`.
    Acknowledgement-key rotation is not applicable (no acknowledgement exists).
- Any deviation from the scenarios' setup that was necessary before running:
  none beyond the role mapping above. The cases were run against the guard's
  own modules (`Guard`, `mandate`, `intent`, `ledger`, `verify`), not against
  the reference implementation in this repository.

## Per-case results

Outcome is one of: **pass** / **fail** / **not run** / **not applicable**.
"Evidence" is a link to, or a hash of, the artifacts that support the outcome.

| Case | Outcome | Deviations from the scenario as written | Evidence / artifact references |
|---|---|---|---|
| IA-T1 receipt | **fail (unmet)** | None. Recorded as unmet, not as agreement. | `set_envelope()` returns `None`; no acknowledgement emission code path exists. Run output `arjun_run_output.txt`. |
| IA-T2 binding | **fail (unmet)** | None. | Same as IA-T1: no acknowledgement exists to bind or swap. |
| IA-T3 receipt ≠ enforcement | **not applicable** | The guard does not fill the receiver role; receipt ≠ enforcement is a property of a receiver's acknowledgement. | Executor note only: `decide()` is enforcement and is fail-closed (see IA-T7). |
| IA-T4 between decision and execution | **pass (executor side, partial)** | The revocation-request / received-time half is receiver-side and is not filled. | Pre-revocation decision ALLOW names the state ref `sha256:a4f8cb5ee09…` and receipt `sha256:a6e02f57c07…`; post-revocation `decide()` DENY (`mandate: revoked`); ledger orders charges (1 entry, head `145b1131e9a081dc56…`). Receipt / ledger-head hashes are run-specific (see Environment); `arjun_run_output.txt` is the authoritative record. |
| IA-T5 unauthorised request | **not applicable** | The local model has no third-party request surface; recorded not applicable by the drafter. | Executor note only: `set_envelope()` refuses a differing `kid` / `human_pub` / `payer`, so an unauthorised swap has no effect. |
| IA-T6 replay and privacy | **pass (executor side, partial)** | The acknowledgement-key-rotation and stale-ack-still-verifies halves are receiver-side and are not filled. | Duplicate `charge_id` refused at the ledger ("replay: charge_id 'c1' already committed"); replayed charge via `decide()` → DENY (`policy: replay`). |
| IA-T7 uncertain evidence | **pass (executor side, fail-closed), with caveat** | The receiver-side halves (lost ack, issuer unable to sign, statement never arrives) are not filled. See caveat in notes. | Ledger fault → `decide()` DENY (`ledger: another writer holds the ledger lock`), never ALLOW. Caveat: this DENY receipt does not recompute as DENY offline. |
| IA-T8 join counterexample | **fail (counterexample confirmed)** | None. This is the confirmed implementation finding, not a malfunction. | `mandate_ref` changes on revocation (`sha256:a4f8cb5ee09…` → `sha256:8976a5cf5ea…`); `policy_bound_ref` stable but identical-term COLLIDE (`sha256:7febcafd309…`); `set_envelope()` returns `None` → no stable auth-id / linkage artefact. |

## Per-case notes

For any fail, not-applicable, or deviation above: what actually happened, and
which expected observation could not be made (or could be made but should not
have been).

- IA-T1: the guard emits no acknowledgement. The expected observation, that a
  verifiable acknowledgement exists, could not be made because the guard does
  not fill the receiver role today. Recorded as unmet, consistent with the
  drafter's recording, not as agreement.
- IA-T2: no acknowledgement exists to bind, so the swap / non-swap observation
  could not be made. Same reason as IA-T1.
- IA-T3: not applicable: the guard does not fill the receiver role. (The
  executor-side enforcement property, `decide()` being fail-closed, is
  demonstrated under IA-T7 and under a hostile-input check, but that is the
  executor role, not a receiver acknowledgement.)
- IA-T4: the executor side is established: the decision receipt names the
  state reference it relied on, the ledger orders committed charges, and
  post-revocation `decide()` DENIES. The received-time / revocation-request
  half is receiver-side and is not filled. See closeout for the identity /
  state-reference detail.
- IA-T5: not applicable: the local model has no third-party request surface.
  As a defence-in-depth executor property, `set_envelope()` refuses a differing
  `kid` / `human_pub` / `payer`, so an unauthorised swap causes no effect.
- IA-T6: "at most one revocation effect" is established on the executor side as
  "at most one committed charge per `charge_id`": the ledger refuses a duplicate
  and `decide()` returns DENY `policy: replay`. The ack-key-rotation and
  stale-ack-still-verifies halves are receiver-side and are not filled (no
  acknowledgement exists).
- IA-T7: a ledger fault yields a fail-closed DENY, never ALLOW; the safety
  property holds. **Caveat (reported, not hidden):** this DENY receipt does not
  recompute as DENY offline. `verify_decision` recomputes the policy verdict
  from the ledger snapshot, which is empty because nothing was committed, so it
  recomputes ALLOW and flags the receipt ("verdict: recomputes as ALLOW, receipt
  claims DENY"). The runtime fault (lock held) is transient and is not captured
  in the offline material. A verifier should be aware that a ledger-fault DENY
  is a runtime safety decision, not an offline-recomputable denial.
- IA-T8: the counterexample is confirmed. Joining solely on the changing
  `mandate_ref` fails (A1 → A1′). Joining solely on the shared human identity is
  ambiguous: `policy_bound_ref` is stable across revocation but is a terms
  digest, so identical-term mandates collide. No stable auth-id or pre/post
  linkage artefact exists (`set_envelope()` returns `None`). A correct join is
  not achievable with today's artefacts.

## Closeout 2026-12-16 additions

- For IA-T4, record separately: the stable authority identity each artifact
  names, and the specific authority-state/version reference each artifact
  names. If the state reference changed across revocation, state what
  verifiable pre/post linkage you used.
  - **Stable authority identity named by each artifact:** the ALLOW receipt's
    `countersign` field carries `human_pub` (and `kid`), i.e. the human's key,
    but that names a person, not a mandate, which is exactly the IA-T8
    ambiguity (one payer can hold many mandates). The receipt also names
    `mandate_ref` (the authority state) and `policy_bound_ref` (the terms
    digest); neither is a stable, non-colliding mandate identity. No artefact
    today names a unique, stable mandate identity.
  - **Authority-state / version reference:** `mandate_ref`, which changed across
    revocation (`sha256:a4f8cb5ee09…` active → `sha256:8976a5cf5ea…` revoked).
  - **Verifiable pre/post linkage used:** none. `set_envelope()` returns
    `None`, so no linkage artefact exists today. We do not treat the
    recomputable `policy_bound_ref` as a linkage artefact, and we do not treat
    it as a signed receiver acknowledgement.
- Distinguish, where relevant, acknowledgement-signing-key rotation from
  rotation of the human authority's signing key; report them separately.
  - **Human-authority signing-key rotation:** refused by `set_envelope()` on a
    differing `kid` / `human_pub` ("envelope swap refused: different human key
    or payer"). Reported separately.
  - **Acknowledgement-signing-key rotation:** not applicable: the guard emits
    no acknowledgement, so there is no ack-signing key to rotate.
- "Not applicable" must name the role your system does not fill (requester /
  receiver / executor / verifier / remote endpoint / local envelope); it is an
  explicit outcome, not an omission.
  - IA-T3, IA-T5, and the ack-rotation / receiver halves of IA-T6 / IA-T7:
    **not applicable: receiver role not filled** (local model; no remote
    revocation endpoint, no acknowledgement emission).

## Semantic objections

Free text. Places where the scenario's expected semantics seem wrong,
ambiguous, stronger than the underlying construction supports, or weaker than
they should be.

> 1. **IA-T7 offline verifiability.** A ledger-fault DENY is a runtime safety
>    decision, but it is not independently verifiable as DENY from public
>    material: `verify_decision` recomputes ALLOW from the empty ledger
>    snapshot and flags the receipt. We record this as an observed property
>    rather than a pass. If the scenario's intent is that every DENY receipt be
>    offline-recomputable, the current construction does not achieve that for
>    runtime faults, and the scenario should say so.
> 2. **IA-T8 stable identity.** Confirms that a stable terms digest
>    (`policy_bound_ref`) is not a stable mandate identity, and that no stable
>    auth-id or linkage exists today. We did not treat the recomputable content
>    address as a signed receiver acknowledgement merely because its hash is
>    reproducible, per the drafter's guidance.
> 3. **Pinned human key vs stable authority identity.** The guard pins the
>    human key (`kid` / `human_pub`), which prevents silent key swaps, but it
>    also means the receipt cannot name a stable authority identity that
>    survives rotation. This is a tension between "pin the key" and "name a
>    stable identity" that the scenario could make explicit.

## Summary

- Cases run: outcomes recorded for all 8 cases (IA-T1 … IA-T8). Note: the
  template's summary line reads "Cases run: _ of 7", but the synthetic set
  lists 8 cases; we record 8.
- Headline divergences:
  1. IA-T1 / IA-T2 unmet: the guard emits no acknowledgement (receiver role
     not filled today).
  2. IA-T7: a ledger-fault DENY is fail-closed (never ALLOW) but does not
     recompute as DENY offline.
  3. IA-T8: counterexample confirmed, no stable mandate identity or linkage
     exists today; identical-term `policy_bound_ref` collides.
- May this report be quoted / linked publicly? **Ask first.**