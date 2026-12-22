# EXPECTATIONS ADDENDUM — currency comparability and terms usability in H2-R2

Status: FROZEN BEFORE IMPLEMENTATION, 22 Dec 2026 (second-corrections
cycle). This addendum is ADDITIVE. It does not modify any previously
frozen artefact: EXPECTATIONS.md (frozen at 5184211), the addendum of
the addendum cycle, or EXPECTATIONS-REVISED-2026-12-22.md (frozen at
d5b01fa). Every expectation in those documents, and every result in
RUN-REPORT-CORRECTED-2026-12-22.md, stands unchanged. This addendum
freezes two NEW cases families that the independent second-pass review
of the corrected module (22 Dec 2026) found OUTSIDE the frozen cases
and recorded in that run report as future-freeze candidates:

- G1. `h2_r2_decision` never compared the request currency against the
  terms currency: a USD 50 request against EUR R1 terms (cap 1000)
  returned Authorized, because the amount was compared numerically
  against a cap denominated in a different currency.
- G2. An authoritative current-state record lacking `current_terms`
  raised KeyError instead of returning INDETERMINATE.

Arjun Garg directed on 22 Dec 2026 that both gaps be fixed, under a
new freeze, before the associated OAuth reply is sent. This document
is that freeze. Implementation follows it; if a run result contradicts
a frozen expectation here, the run stops and the contradiction is
reported — the freeze is not edited to fit the result.

All data synthetic. Vocabulary is the module's existing vocabulary
(ESTABLISHED / NOT_ESTABLISHED / INDETERMINATE for the H2 family).
No new claims are made: no EMILIA conformance, no JCS conformance,
no full verifier behaviour, no working-group adoption.

---

## Part G — Placement and semantics common to both gaps

The H2-R2 decision procedure (EXPECTATIONS-REVISED Part F.2) gains two
gates, in this order, after the existing checks and before the
action/amount evaluation of requirement R4:

1. R1 same-(iss, grant) check — unchanged.
2. R2 authority (source-marker) check — unchanged.
3. **G2 terms-usability gate (new)** — the record's `current_terms`
   must be present and usable (defined below).
4. **G1 currency-comparability gate (new)** — the request currency
   must be the terms currency (defined below).
5. R4 action/amount evaluation — unchanged.

Both new gates produce the module's established cannot-decide outcome:
decision **INDETERMINATE**, `current_payment_permission` **None** (the
same shape as the R3 cannot-decide returns), with a `decision_basis`
string naming the reason. Neither gate ever produces Authorized or
Denied, and neither ever raises an exception.

Why INDETERMINATE and not Denied: Denied, in this module, asserts that
the current terms were evaluated against the request and refuse it
(action absent, or amount above the cap). A currency mismatch means
the terms were NOT evaluated against the request — the cap is
denominated in the terms currency and no conversion is defined in this
model, so comparing the amounts numerically would treat unlike units
as like. A missing or unusable `current_terms` likewise means there
is nothing to evaluate. Both are cannot-decide states, the same
category Part F.2 R3 already assigns to unavailable, wrong-grant,
wrong-issuer and non-authoritative records. The evidence-finding value
NOT_ESTABLISHED is not used: it belongs to evidence findings (Part A),
not to decisions.

## Part G1 — Currency comparability

- The payment request carries a currency (the frozen F.2 inputs already
  list it: "action and amount (and currency)"). The current terms
  carry a currency; the terms' pay cap is denominated in that currency.
- If the request has no currency field, comparability cannot be
  established: INDETERMINATE, basis naming the missing field.
- If the request currency differs from the terms currency:
  INDETERMINATE, basis naming both currencies. This holds regardless
  of the requested action or amount — the gate precedes R4, so a
  request that would also fail the action check is INDETERMINATE, not
  Denied: the procedure does not reach the action check for a request
  it cannot denominate.
- If the currencies match, behaviour is exactly as frozen in Part F.2
  (positive controls below).

Frozen cases (all with an authoritative record for the same
(iss, grant), source marker present, usable terms unless stated):

| Case | Inputs | Expected |
|---|---|---|
| H2-R2-CUR-MISMATCH | R1 terms (actions ["pay","read"], pay cap EUR 1000, currency EUR); request pay **USD** 50 | Decision INDETERMINATE; permission None; basis names USD and EUR. (The second-pass probe showed this input returned Authorized before this freeze.) |
| H2-R2-CUR-MISMATCH-R2 | R2 read-only terms (actions ["read"], pay cap EUR 0, currency EUR); request pay **USD** 50 | Decision INDETERMINATE (placement control: the currency gate precedes the action check; NOT Denied) |
| H2-R2-CUR-MISSING | R1 terms as above; request pay 50 with **no currency field** | Decision INDETERMINATE; basis names the missing currency |
| Positive controls (already frozen, re-cited) | H2-R2-ALLOW (EUR request, EUR R1 terms) and H2-R2 main (EUR request, EUR R2 terms) | Unchanged: Authorized and Denied respectively — matching currency leaves both decision directions intact |

## Part G2 — Terms usability

- After R1 and R2 pass, the record's `current_terms` must be present
  and usable: a mapping carrying the fields the decision reads —
  `actions`, `pay_cap` and `currency`.
- `current_terms` absent, None, not a mapping, or missing any of
  those fields → INDETERMINATE, basis stating that the record carries
  no usable current terms. Never an exception (the pre-freeze KeyError
  is the defect), never Denied.
- A record with complete `current_terms` behaves exactly as frozen
  (neighbouring control: the H2-R2 main case).

Frozen cases (authoritative record, same (iss, grant), EUR 50 pay
request unless stated):

| Case | Inputs | Expected |
|---|---|---|
| H2-R2-TERMS-ABSENT | Record with NO `current_terms` key | Decision INDETERMINATE; no exception raised |
| H2-R2-TERMS-NULL | Record with `current_terms` = None | Decision INDETERMINATE; no exception |
| H2-R2-TERMS-UNUSABLE | Record with `current_terms` = "read-only" (a string, not a mapping) | Decision INDETERMINATE; no exception |
| Neighbouring control | H2-R2 main case (complete terms present) | Unchanged: Denied, permission Absent |

## Interaction with the frozen matrix

- H2 itself is untouched: H2-eff remains INDETERMINATE, and every
  H2-R2 result continues to state it.
- The separation rule of Part F.2 is unchanged and now extends to the
  new gates: an implementation that answers any Part G case with
  Authorized or Denied, or raises an exception on any Part G2 case,
  fails these expectations.
- No Part D or Part E case is affected: the new gates sit inside the
  H2-R2 decision procedure only.

## Execution status

Frozen 22 Dec 2026 under Arjun Garg's explicit direction of the same
date (fix both second-pass gaps before the OAuth reply is sent),
under his repository-execution approval of 22 Dec 2026. Six new
case-records are frozen here (H2-R2-CUR-MISMATCH, H2-R2-CUR-MISMATCH-R2,
H2-R2-CUR-MISSING, H2-R2-TERMS-ABSENT, H2-R2-TERMS-NULL,
H2-R2-TERMS-UNUSABLE); the corrected suite is therefore expected to
report 35 case-records (29 previously frozen + 6), with the baseline
23 checks and all prior results unchanged.
