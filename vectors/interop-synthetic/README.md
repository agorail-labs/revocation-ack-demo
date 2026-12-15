# Interop-synthetic vectors — SYNTHETIC, semantic level

**All material in this directory is SYNTHETIC.** Tokens, mandates, keys,
identities, times and signatures are test fixtures invented for these cases.
Nothing here is output from a running system, evidence of interoperability,
or a claim that any implementation — including the demonstration in this
repository — passes these cases. These are **semantic scenarios, not
executed conformance tests**: each case defines the observations a verifier
must and must not be able to make *if* the case is run. No case in this
directory has been executed against any system, and this directory records
no pass/fail result for any system. They have not been run against AlgoVoi
Agent Guard, GUARDAID, or Mandrel; those projects' maintainers were invited
to evaluate the semantics on the OAuth WG list (December 2026 thread
"Supporting agent delegation work: RFC 9396 and human-signed spend
mandates"), and no result from them is recorded here.

## What these are

`revocation-ack-interop-synthetic.json` instantiates, for the candidate
profile in Appendix A of draft-garg-oauth-revocation-acknowledgement-03,
the seven implementation-neutral tests in the accompanying proposal
(T1–T7: receipt; request binding; acknowledgement ≠ enforcement; revocation
between decision and execution; unauthorised/refused requests; replay and
privacy; uncertain or unavailable evidence).

Each case is stated at the semantic level — actors, a timeline, and the
observations a verifier must and must not be able to make — because the
proposal's pass criteria are about claims, not bytes. One assumption the
timelines make explicit rather than silent: each timestamp comes from the
clock of the party that recorded that event (the receiver's clock for a
received time, the executor's for a decision or execution), the synthetic
timeline idealizes them onto one clock, and cross-system ordering is a
causal claim whose strength depends on clock trust and synchronization —
see the `clock_assumptions` field of case IA-T4. Signature fields are
placeholders (`SYNTHETIC-SIGNATURE-PLACEHOLDER`): a byte-level
instantiation is the responsibility of whichever profile or implementation
runs the case, and producing one from these files requires no permission
and implies no endorsement.

## How another implementer can use them

1. Map the roles (requester / receiver / executor / verifier) onto your
   system.
2. For each case, substitute your own artifacts for the placeholder
   artifacts, keeping the timeline and the claim-level expectations.
3. Report pass / fail / not-applicable per case, with the artifacts or
   their hashes. `RUN-REPORT-TEMPLATE.md` in this directory is a ready-made
   form for that report; it asks for your environment and clock-source
   assumptions and for any semantic objections, and it does not require
   adopting this repository's implementation or message format. A
   divergence on a claim-level expectation — especially
   T3 (a verifier deriving effect from an acknowledgement) or T7
   (uncertainty being silently resolved) — is the interesting result.

## Relationship to the other vector files

`vectors/test-vectors-expanded.json` describes the pinned Python
experiment's actual behaviour at commit 52d0285. These interop-synthetic
cases are a separate, forward-looking set: where the two disagree, the
expanded file is the record of what the experiment does, and these files
are a proposal for what an interoperable profile should require.
