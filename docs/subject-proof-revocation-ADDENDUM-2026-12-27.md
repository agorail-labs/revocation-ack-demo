# Subject-proof revocation — additive freeze, 27 December 2026

Addendum to docs/subject-proof-revocation-EXPECTED.md (frozen
2026-12-26). Motivated by Ilja Radusch's independent review and run
of the published package (private mail, 27 December 2026): he ran
the original 14 cases (14/14; 106/106 overall) and identified, by a
probe, that the model accepted a proof token issued to a different
client, contrary to subject-proof -04 Verification step 3, and that
no case covered a delegated token as proof (step 6). These rules
were inside the scope the original package expressly assumed; this
addendum brings steps 3 and 6 into the model. The original 12 cases
and 2 baselines are unchanged.

Model changes (narrow):

- A token record gains the issuing client and a delegated marker
  (issued under a grant that delegates the user's authority to an
  actor, or carrying an `act` claim — modelled as one flag).
- Proof usability requires: token exists, not revoked, its grant not
  ended, its client equals the authenticated caller (step 3), and
  it is not delegated (step 6). Failure of any is "no proof":
  uniform 200, no state change.
- Steps 2, 4 and 5 remain modelled as before (in-process validity
  and AS token state; subject from the AS's own record).

Additive frozen cases:

- SP-13: client B's live token presented as proof by authenticated
  client A, naming A's own subject's grant → 200; no state change.
- SP-14: a delegated token presented as proof by its own client →
  200; no state change.
- SP-15 (strengthened SP-6): for unknown and foreign selector
  values, a full snapshot of all grant and token state (subjects,
  clients, ended flags, revoked flags) is identical before and
  after the requests.
- SP-16 (actual-model controls): two test-local variants of the
  real model — (a) with the step-4 proof-grant exclusion removed,
  the SP-4 scenario ends the proof's own grant (the case detects
  the error in the real code path); (b) with caller binding
  removed, the SP-13 scenario ends the target grant. Variants exist
  only inside the test module; they are not shipped code.

Recorded limit (no code): subject-proof -04 Section "Effect of
Revocation" covers a refresh request in progress when revocation is
processed; the model is sequential and does not model in-progress
refresh concurrency. Listed as a limitation, not a case.
