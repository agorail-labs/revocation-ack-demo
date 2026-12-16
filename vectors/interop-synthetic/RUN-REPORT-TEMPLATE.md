# Run report — revocation acknowledgement interop scenarios

Copy this file, rename it (e.g. `run-report-<system>-<date>.md`), and fill
it in. Every field is optional except the per-case outcomes; identifying
information may be omitted or given under a project name.

This template is implementation-neutral. It does **not** require adopting
the reference implementation in this repository, its message format, or
its candidate profile: map the roles onto your own system, run the cases
against your own revocation intake, and report what a verifier could and
could not observe. A report that records a *disagreement* with a scenario's
expected semantics is as valuable as one that records a pass — use the
semantic-objections section.

The scenarios themselves are in `revocation-ack-interop-synthetic.json`
(cases IA-T1 … IA-T8). They are semantic scenarios, not an executed
conformance suite; this report is where an actual run gets recorded.

---

## Reporter

- System / implementation (name and version, or project pseudonym):
- Reporter (name or handle, optional):
- Date of run:
- Contact for follow-up (optional):
- Link to this report's canonical location (if published):

## Role mapping

How the scenario roles map onto your system (one system may fill several):

- Requester:
- Receiver:
- Executor:
- Verifier (who checked the artifacts, and from what material — published
  keys, recomputation, logs):

## Environment and assumptions

- Deployment shape (single service / distributed; which components hold
  which role):
- **Clock sources**: for each role that records a time, what clock it uses
  (system clock, NTP-disciplined, monotonic + wall pair, ledger sequence,
  other), and what synchronization or trust exists *between* the clocks
  (e.g. "same host", "NTP, ±250 ms observed skew", "no shared clock —
  ordering is causal only"):
- Key publication / discovery used by the verifier:
- Documented policy choices the run relied on (link or quote):
  - Unauthorised / refused requests (IA-T5): error-and-no-receipt, or
    uniform received-only response:
  - Identical-retry behaviour (IA-T6):
  - Signing-failure behaviour (IA-T7 run B):
  - Key-rotation / retired-key retention:
- Any deviation from the scenarios' setup that was necessary before
  running (e.g. different intake than a revocation endpoint):

## Per-case results

Outcome is one of: **pass** / **fail** / **not run** / **not applicable**.
"Evidence" is a link to, or a hash of, the artifacts that support the
outcome — redacted or synthetic artifacts are fine.

| Case | Outcome | Deviations from the scenario as written | Evidence / artifact references |
|---|---|---|---|
| IA-T1 receipt | | | |
| IA-T2 binding | | | |
| IA-T3 receipt ≠ enforcement | | | |
| IA-T4 between decision and execution | | | |
| IA-T5 unauthorised request | | | |
| IA-T6 replay and privacy | | | |
| IA-T7 uncertain evidence | | | |
| IA-T8 join counterexample | | | |

## Per-case notes

For any fail, not-applicable, or deviation above: what actually happened,
and which expected observation could not be made (or could be made but
should not have been).

- IA-T1:
- IA-T2:
- IA-T3:
- IA-T4:
- IA-T5:
- IA-T6: revocation retry idempotence; executor execution replay prevention; acknowledgement verification, retention and non-credential properties (report separately).
- IA-T7: runtime fail-closed decision; recorded claim; retrospective verification of the reason (report separately; identify retained fault evidence or mark absent/unknown).
- IA-T8: stable mandate identity versus terms digest or human key; authenticated evidence of state linkage; authority continuity under key rotation, if applicable.

## Closeout 2026-12-16 additions

- For IA-T4, record separately: the stable authority identity each artifact names, and the specific authority-state/version reference each artifact names. If the state reference changed across revocation, state what verifiable pre/post linkage you used.
- Distinguish, where relevant, acknowledgement-signing-key rotation from rotation of the human authority's signing key; report them separately.
- "Not applicable" must name the role your system does not fill (requester / receiver / executor / verifier / remote endpoint / local envelope) — it is an explicit outcome, not an omission.

- For IA-T4, report what evidence supports each causal edge and mark relative ordering unknown where that evidence is missing. A matching identity alone does not establish order.
- For IA-T8, specify whether a linkage record is signed or independently derived from authenticated evidence, who is authorized to assert the transition, and what binds the ordered references to the same authority. A content address alone is not authentication.

## Semantic objections

Free text. Places where the scenario's expected semantics seem wrong,
ambiguous, stronger than the underlying construction supports, or weaker
than they should be — for example: a binding claim you believe is
overstated, a clock or ordering assumption that does not hold in your
environment, or a case where evidence of request receipt could be misread
as evidence that an authority existed. Objections are the primary input
for revising the scenarios; please be specific about which observation
in which case you are objecting to.

>

## Summary

- Cases with outcomes recorded: _ of 8
- Cases actually exercised (separately from not run / not applicable):
- Headline divergences (if any):
- May this report be quoted / linked publicly? (yes / no / ask first)
