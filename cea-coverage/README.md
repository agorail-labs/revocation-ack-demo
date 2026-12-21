# CEA coverage matrix — Garg drafts (prospective evaluation)

An honest, reproducible coverage matrix evaluating two published Internet-Drafts by **Arjun Garg** against the requirements in the CEA/Vaultys gap-analysis draft (draft-cea-list-vaultys-oauth-agent-deleg-reqs-gaps-00):

- draft-garg-oauth-revocation-acknowledgement-04 (20 December 2026)
- draft-garg-audit-authorization-in-force-02 (16 December 2026)

Both Garg drafts postdate the CEA corpus freeze of 22 October 2026, so this is a **prospective** evaluation for the CEA/Vaultys authors' next revision — not a CEA/Vaultys verdict. The CEA/Vaultys authors confirmed on 21 December 2026 that they will look at both drafts for the next revision, subject to their inclusion criteria, and evaluate them against all sub-requirements.

**Headline result (16 rows assessed — all of CEA R6 and R12): Full 0 · Partial 3 (R6(a), R6(i), R12(g)) · None 13.** No coverage is claimed for the other 95 CEA sub-requirements. The two partials Arjun put forward on 18 December 2026 hold only at the scope he stated: R12(g) at artifact level only, R6(i) at evidence-model level only.

## Files

- [`coverage-matrix.md`](coverage-matrix.md) — methodology, document versions with SHA-256 hashes of the evaluated texts, and the full matrix with justifications grounded in both documents.
- [`coverage-matrix.csv`](coverage-matrix.csv) — the same matrix in CSV form.

## Reproduce

Fetch the three plain-text drafts from the IETF archive, verify the SHA-256 hashes recorded in `coverage-matrix.md`, and check each row against the cited sections.

## Attribution

Author: Arjun Garg. Hosting initiative: [Agorail Labs](https://agorail.org). This evaluation is the author's own work; it is not affiliated with or endorsed by CEA, LIST, Université Paris Saclay, or Vaultys. See [`CITATION.cff`](CITATION.cff).
