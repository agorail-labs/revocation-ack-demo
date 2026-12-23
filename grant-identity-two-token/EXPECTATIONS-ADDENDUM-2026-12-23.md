# Expectations addendum — frozen 23 December 2026 (before implementation)

Origin: Iman Schrock, reviewing the experiment on the OAuth grant-identifier
thread (23 December 2026), asked for one check to be added before the
expected results are relied on: an observation at the intermediate point of
the main scenario, after the second token is issued and before the parent
revocation is processed. The original EXPECTATIONS.md (frozen at b1e0a2f)
is not edited; this addendum freezes one additional observation and one
additional discrimination, additively.

## O1 — intermediate observation (main scenario, EITHER rule, order P then Q)

Sequence point: B has issued T1 from parent (A, P) and then T2 from parent
(A, Q), both under local grant L for the same resource server. B has NOT yet
processed any revocation. At this point, an introspection check by the
resource server observes:

- T1: Active
- T2: Active

Rationale (Iman's, recorded as given): a server that forgot P the moment it
issued the second token would fail this check, even though it could still
produce the correct post-revocation result for T1 — passing the main case
for the wrong reason. O1 is the observation that excludes that failure
mode: the post-revocation asymmetry is only meaningful if both tokens were
observably live, through retained parent relationships, immediately before
the revocation was processed.

## O1 discrimination — the latest-parent-only baseline at the same point

The latest-parent-only baseline (control C2's baseline: B retains only the
most recently recorded parent, (A, Q)) is evaluated at the same intermediate
point. Frozen expectation: it does NOT observe T1 as Active there, because
the (A, P) edge it discarded is the only path by which T1's parent status
resolves. O1 therefore distinguishes the conforming record from the
latest-only record BEFORE any revocation is processed, in addition to the
post-revocation distinction C2 already freezes.

## Scope

O1 is an observation about the model's introspection at a stated sequence
point. It changes no frozen expectation in EXPECTATIONS.md; the main case
and C1–C10 stand as frozen. An implementation reporting against this
package should report O1 alongside the main case.
