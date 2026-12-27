# Subject-proof revocation — independent implementation

An independent, in-process implementation of the Revocation section
of draft-radusch-oauth-subject-proof-04, built from the public
specification text only (no access to the author's implementation).
It integrates draft-garg-oauth-grant-identifier-01's grant definition
as subject-proof -04 adopts it, and the grant-named signed
acknowledgement of draft-garg-oauth-revocation-acknowledgement-04.

Author: Arjun Garg (Agorail Labs). Subject-proof is the work of Ilja
Radusch (Fraunhofer FOKUS); this implementation is an independent
reading of his published text, offered for evaluation. Disagreement
and negative results are findings, not failures of the exercise.

## Run it

```
python3 -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest tests/test_subject_proof.py -q   # 14 cases
.venv/bin/python -m pytest tests/ -q                        # full suite
```

## Traceability (specification → implementation)

| subject-proof -04 | Where | Status |
|---|---|---|
| Grant is a continuing authorization, not its tokens (Terminology, following GRANT-IDENTIFIER) | `_Grant` is state independent of its token set | Implemented |
| Identifier issuer-scoped, stable, never reused | server-assigned `dlg_id`; selector digest is issuer-scoped | Implemented (model) |
| Processing 1: verify the proof | proof = live AS-issued token; proven subject from AS records; caller binding (step 3) and non-delegated proof (step 6) enforced since the 2026-12-27 addendum | **Partial** — steps 2/4/5 in in-process form; cryptographic validation out of scope |
| Processing 2: select the proven subject's grant by dlg_id; unknown value selects nothing; continuing grant selected with no live tokens | `revoke_subject_proof` selection | Implemented (SP-2, SP-6, SP-7) |
| Processing 3: end the grant; revoke all its tokens; effect before response | state change precedes the returned response | Implemented (SP-1) |
| Processing 4: other grants untouched; never end the proof's own grant | explicit exclusion | Implemented (SP-3, SP-4) |
| Uniform 200 for authenticated requests (invalid proof, unknown/other/ended grant) | all non-error paths return 200 | Implemented (SP-5..SP-8) |
| Failed client authentication is an error, no receipt | 401 invalid_client | Implemented (SP-9) |
| Temporary inability to determine the subject's grants → 503, independent of dlg_id | `store_available` flag | Implemented (SP-10) |
| Effect: no new issuance under an ended grant, incl. later assertions; introspection inactive | `issue_token` returns None; `introspect` | Implemented (SP-1, SP-2) |
| Ordinary RFC 7009 request (no subject_proof_token) unaffected | separate `revoke_token_ordinary` | Implemented (SP-11) |
| Signed acknowledgement covers receipt of the request (REVOCATION-ACK) | grant-named receipt, state "received", verified by the existing grant-named verifier | Implemented (SP-12) |
| CAEP session-revoked event (SHOULD) | — | Out of scope |
| AS metadata parameters | — | Out of scope |
| Introspection with subject_proof_token (Section "Introspection") | basic active/inactive only | Partial |

## Ambiguities and assumptions recorded

- The -04 text's selector rule is stated in its Section 4.1; the
  author's own proposed -05 wording (caller must send to the
  assigning AS; iss check when taking the identifier from a token)
  is **not** implemented here, because this implementation targets
  the published -04 text. The model interprets every value in its
  own namespace only (SP-6).
- Effect-before-response is implemented for requests that select and
  end a grant; the uniform 200 does not reveal whether that happened.
  Response *timing* differences between ending and not ending are
  not modelled; the draft does not address timing yet (the author
  has flagged this as an open question).
- Proof verification is modelled, not implemented in full (above).

## Expected results

SP-1..SP-12 as frozen in `docs/subject-proof-revocation-EXPECTED.md`,
plus two distinguisher baselines (a token-set grant model fails
SP-2; a model without the step-4 exclusion fails SP-4). Author-run
baseline at the original publication: 14/14 new cases, 106/106 full
suite, clean checkout. An independent evaluator (the specification's
author) subsequently ran the published package and reported the same
14/14 and 106/106, and identified by a probe that caller binding was
not enforced; that finding produced the additive freeze of
2026-12-27 (`docs/subject-proof-revocation-ADDENDUM-2026-12-27.md`):
SP-13 (cross-client proof), SP-14 (delegated proof), SP-15 (full
state snapshots for unknown selectors), SP-16 (controls run against
variants of the real model). Revised author-run baseline: 18/18
subject-proof tests, 110/110 full suite. The evaluator subsequently
ran the corrected revision as well (18/18; 110/110) and confirmed
the new cases cover his points; both independent runs, his reported
environment, and the scope limits are recorded in
`docs/subject-proof-revocation-VALIDATION.md`.

Not modelled: a refresh request in progress when revocation is
processed (the specification's Effect section covers it; this model
is sequential).

## Reporting a run

Use `docs/subject-proof-revocation-RUN-REPORT-TEMPLATE.md`. Report
agreements and divergences with the same precision; a divergence
against the frozen expectations is a result about this
implementation or about the specification text, and either is useful.
