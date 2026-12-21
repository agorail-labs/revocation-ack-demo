# GUARDAID interoperability test package — v0.3 cancellation evidence

Version: **guardaid-interop-v0.3.0** · Author: **Arjun Garg** · Hosted by
**Agorail Labs**, a research initiative — https://agorail.org

An interoperability test package that asks one neutral question: can
GUARDAID v0.3's existing cancellation-evidence mechanism — the dispenser
keeping the cancellation as received, with its receipt time, in a log
sealed per period, consultable by the principal through the claim query,
with **no separate signed acknowledgement** — satisfy the evidence
properties that draft-garg-oauth-revocation-acknowledgement-04 separates?

The frozen answer, written before any code (see `EXPECTATIONS.md` and the
first commit on this branch): for most properties, **yes**. GUARDAID's
mechanism satisfies receipt-vs-effect distinction, independent
verification of exported sealed records, binding to the cancellation
actually presented, cessation of new issuance while previously issued
tickets run, and the refused/unauthorized record. It satisfies
requester-held evidence only **partially** (evidence is held only after a
successful claim-query export) and not at the moment the claim query is
unavailable or the cancellation never arrived — the cases record those
limits honestly (GA-03, GA-04, GA-08), including Fabiana Martínez's own
observation that a principal whose cancellation never reached the
dispenser has no proof under either design. Two privacy properties
(GA-15, GA-16) are **not specified in v0.3** in the available sources;
the cases state the property and report the model result only.

## Contents

- `EXPECTATIONS.md` — frozen expectations, sources, neutrality rule,
  pinned inputs. Committed before the implementation.
- `cases.json` — machine-readable pinned inputs and the 20 cases
  (GA-01…GA-17, PC-01, NC-01, NC-02) with their frozen GUARDAID verdicts.
- `src/guardaid_model.py` — a local reference **model** of the v0.3
  mechanism, clearly a model: not GUARDAID, not VITRIXY code, no
  conformance claim about any real implementation. Standard library only.
- `tests/run_cases.py` — the executable cases; `tests/test_guardaid_interop.py`
  — pytest wrapper.
- `results/run-report-reference-model.json` and
  `results/RUN-REPORT-REFERENCE-MODEL.md` — the author's own run against
  the model: **20 of 20 cases pass** (17 GA cases, 1 positive control,
  2 negative controls).
- `RUN-REPORT-TEMPLATE.md` — an implementation-neutral template for
  Fabiana / VITRIXY, or any implementer, to report results from a real
  system without adopting this package's model or formats.

## Run it

```sh
python3 -m venv .venv && .venv/bin/pip install pytest
PYTHONPATH=guardaid-interop-v0.3/src .venv/bin/python -m pytest guardaid-interop-v0.3/tests -q
PYTHONPATH=guardaid-interop-v0.3/src .venv/bin/python guardaid-interop-v0.3/tests/run_cases.py --out /tmp/guardaid-run.json
```

## Sources

draft-martinez-guardaid-00 (core v0.2 text; no v0.3 draft is published on
the datatracker as of 21 Dec 2026), and Fabiana A. Martínez's list
answers of 21 Dec 2026: answers on the open points (02:54 UTC), the
correction to answers 2, 7 and 9 (03:20 UTC), and the acknowledgement of
cancellation messages (11:00 and 11:05 UTC; the latter archived at
https://mailarchive.ietf.org/arch/msg/oauth/bOhzuWhT3HCFQVEJgvTcwdrK9zs).
Section references are in `EXPECTATIONS.md`.

## Licence

Apache License, Version 2.0 — see the repository `LICENSE` and `NOTICE`.
Synthetic data and test keys only.
