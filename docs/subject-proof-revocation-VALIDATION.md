# Independent validation record — subject-proof revocation model

Repository: agorail-labs/revocation-ack-demo, branch
`subject-proof-revocation`. Model and package by Arjun Garg
(Agorail Labs). Specification: draft-radusch-oauth-subject-proof-04
(Ilja Radusch).

This record is published with the evaluator's express permission
(private correspondence, 27 December 2026): "you may publish a short
record of both runs with my name and Fraunhofer FOKUS. Please say
that they are runs of your in-process model, not a test of our
server."

## The runs

Evaluator: **Ilja Radusch, Fraunhofer FOKUS** — the specification's
author, independent of this package's author. Both runs on
27 December 2026, each from a fresh clone with a new virtual
environment, on macOS with Python 3.15.3, cryptography 51.0.1 and
pytest 9.2.0 (environment as reported by the evaluator).

| Revision | Subject-proof tests | Full repository suite |
|---|---|---|
| 796987598c188fb41c199cb1947452af654c9e4d | 14/14 | 106/106 |
| 0f8c74b9391a982db421e6b146385cf0f013229f | 18/18 | 110/110 |

## Feedback, correction, verification

Before the first run, the evaluator reviewed the code and tests and
identified, among other points, two specification ambiguities (the
503 ordering question and the no-selector receipt question), offered
timing wording for the specification's Security Considerations, and
noted that the model did not enforce caller binding.

Between the runs, the package author published an additive
correction (frozen before implementation in
`docs/subject-proof-revocation-ADDENDUM-2026-12-27.md`): caller
binding (Verification step 3) and the non-delegated-proof rule
(step 6) enforced, full state snapshots for unknown selectors
(SP-15), and controls run against variants of the real model
(SP-16). The evaluator's second run covers those cases (SP-13 to
SP-16); in his words, "the caller binding, the delegated proof and
the state snapshots cover my points."

## Scope — read before citing this record

- These were independent runs of Agorail Labs' **in-process model**.
  They were not evaluations of the Fraunhofer authorization server
  or of any deployed system.
- The model has **no HTTP endpoint**; nothing here is a live-server
  interoperability result.
- Full proof verification remains outside the model's scope: steps
  3 and 6 of the specification's Verification section are enforced;
  steps 2, 4 and 5 are modelled in in-process form only, and
  cryptographic token validation is out of scope.
- Independent validation of a model does not establish production
  adoption or protocol conformance, for this package or for the
  specification.

Historical note: the first run's revision was also the subject of
the evaluator's earlier implementation-experience correspondence on
other branches of this repository; those records are separate and
are not restated here.
