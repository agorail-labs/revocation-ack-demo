# Revocation acknowledgements

An OAuth authorization server can give the party that revokes a token a
signed, timestamped acknowledgement it can keep, without breaking RFC 7009
clients. This is a small demonstration that it can, and of what such an
artefact does and does not prove.

**The claim is deliberately small: the request was received, by whom, and
when.** It does not claim the token existed, that it belonged to the
caller, that revocation is complete, that any resource server knows, or
that no payment or action will still happen. A second, optional
acknowledgement says when one simulated resource server learned of the
revocation. Neither is a statement about the world beyond the server that
signed it.

Why bother: RFC 7009 answers a revocation with a bare 200, the same 200
for a token that never existed, and Section 2.2 says the body is ignored.
Signed revocation events exist elsewhere, but they are addressed to the
party whose access is being cut off. The user or client that revoked holds
nothing it could show anyone later — while some bank agreements updated in
2026 keep a customer responsible for an agent's actions until the bank is
told, and one tells the customer to retain evidence of the revocation. No
specification defines what that evidence is. This is one candidate shape,
built to be argued with.

Synthetic data and test keys only. In-process, no sockets, no network, an
injected clock. Not a specification, and not production code.

The requirements are also stated as an Internet-Draft: [draft-garg-oauth-revocation-acknowledgement-00](https://datatracker.ietf.org/doc/draft-garg-oauth-revocation-acknowledgement/).

## How it works

```mermaid
sequenceDiagram
    participant C as Revoking client
    participant AS as Authorization server
    participant RS as Resource server
    C->>AS: POST /revoke  token, ack_nonce<br/>Accept: application/secevent+jwt
    Note over AS: authenticate client, check ownership<br/>(RFC 7009 2.1), invalidate here at once
    AS-->>C: 200 + SET, state "received"<br/>toe = receipt time, aud = client, nonce, token hash
    Note over RS: still accepts the token:<br/>propagation delay (RFC 7009 2.1)
    AS->>RS: revocation arrives, 30s later in the demo
    C->>AS: collect applied acknowledgement (txn)
    AS-->>C: SET, state "applied", toe = applied time, same txn
    Note over C: keep both. Order any later<br/>execution against the two times.
```

Without the `Accept` header — or with `Accept: */*` — the endpoint is
plain RFC 7009: 200, empty body, nothing to ignore. Asking for the
acknowledgement requires a client-supplied nonce (`ack_nonce`, a form
parameter invented here; RFC 7009 defines none), and asking without one is
refused before anything is revoked.

One decoded example, synthetic:

```json
{
  "header": {"alg": "ES256", "kid": "test-key-1", "typ": "secevent+jwt"},
  "claims": {
    "iss": "https://as.example.com",
    "iat": 1000,
    "jti": "ack-0002",
    "aud": "client-a",
    "txn": "txn-0001",
    "toe": 1000,
    "events": {
      "urn:example:oauth:revocation-acknowledgement": {
        "state": "received",
        "token_reference": "sha256:7c27e7bffc3357183235b92ea881951de643c2979df04f7b264425fe0bfd091e",
        "nonce": "demo-nonce-1"
      }
    }
  }
}
```

The token never appears, only a domain-separated SHA-256 reference to it.
The event URI is in the `urn:example` namespace because no one has
registered a real one.

## The invalid-token question, which is the interesting one

RFC 7009 returns 200 for an invalid token on purpose. An acknowledgement
that quietly undid that would be worse than none. Two options are
implemented, and the tests measure what an authenticated client can
distinguish across three requests — its own live token, a token that does
not exist, and a real token issued to another client.

**Option A, attest receipt only (the default).** All three responses are
identical in status, content type, header, claim names, event fields and
state. They differ only in what the client itself supplied (the token
hash, its nonce) and what is fresh per request (`jti`, `txn`, times). The
acknowledgement is true in all three cases, because receipt is all it
claims. That is the argument for the small claim: it can be uniform
*because* it is small.

**Option B, include an outcome** (`include_outcome=True`). Even collapsed
to two values, so unknown and foreign look alike, a live token of your own
becomes distinguishable from both. Any authenticated client gains an
oracle: present a candidate token, learn whether it is real and yours.
That is useful to an honest client debugging, and equally useful to
whoever holds stolen client credentials and a list of candidate tokens.
RFC 7009's uniform 200 gave away none of it.

**Recommendation: A.** The revoker's evidence problem is proving when it
asked, not learning what the server thought of the token; it usually knows
what it held. If a deployment wants outcome information, it should get it
from an authenticated status interface designed and rate-limited for that
purpose, not as a side effect of a receipt.

Two residues, asserted in the tests rather than hidden:

- The **applied** acknowledgement exists only where a revocation took
  effect, so its availability is outcome-bearing even under option A. A
  receipt can be uniform; a completion signal cannot. Anyone standardising
  the second acknowledgement has to decide whether that leak is acceptable,
  and to whom it is offered.
- **Timing** is uncontrolled. A store hit and a miss may take different
  time in a real implementation, signature or no signature.

## Mapping to the RFCs

| Design element | Where it comes from |
| --- | --- |
| `POST /revoke`, form-encoded `token`, optional `token_type_hint` | RFC 7009 §2.1 |
| Client authentication, then ownership check | RFC 7009 §2.1 |
| Invalidation at the authorization server at receipt | RFC 7009 §2.1 |
| A resource server that learns later | RFC 7009 §2.1, propagation delay |
| 200 for unknown and foreign tokens alike | RFC 7009 §2.2, chosen over a literal §2.1 error; see `docs/GOVERNING_TEXT.md` |
| Empty body unless explicitly asked | RFC 7009 §2.2, body ignored by the client |
| Invalid hint ignored | RFC 7009 §2.2 |
| Event identifier is a URI, payload a JSON object | RFC 8417 §1.2, §2 |
| `iss`, `iat`, `jti` always; `aud` always though only recommended | RFC 8417 §2.2 |
| `aud` is the revoking client the acknowledgement is issued to — its original recipient, not whoever later presents it; a relayed ack is verified against the expected revoking client, presenter identity out of band | Profile choice (v0.2); R10 in `REQUIREMENTS.md` |
| No `sub`; subject identified in the payload, by hash | RFC 8417 §2.2, §3 |
| No `exp` | RFC 8417 §2.2, a SET is historical |
| One event, never two logical events in one SET | RFC 8417 §2, §2.2 |
| `txn` ties received and applied together | RFC 8417 §2.2 |
| `toe` is the attested time: receipt time in the received ack, applied time in the applied ack; the two are paired by `txn` | RFC 8417 §2.2 |
| All NumericDate values are integers; the verifier rejects float `iat`/`toe` | Profile choice (v0.2) |
| `typ: secevent+jwt`, `application/secevent+jwt` | RFC 8417 §2.3 |
| Signed although TLS would do for the connection | RFC 8417 §5.1, §6 (retained for audit) |
| SET returned in the revocation response | RFC 8417 §5.2 defines no delivery; this is the demo's choice |
| ES256 only, verifier accepts nothing else | Profile choice; RFC 8417 sets no algorithm |
| `ack_nonce` request parameter | Invented here. RFC 7009 has no request binding |
| Order command, and its limits | RFC 8417 §5.3: time by itself will not guarantee order |

`docs/GOVERNING_TEXT.md` has the quoted passages and the conflicts.
`EXPECTED.md` was written before the code. `RELATED.md` places this
against two individual drafts that touch the same ground.
`REQUIREMENTS.md` is one page on what an interoperable version would have
to settle.

## GUARDAID interoperability test package (guardaid-interop-v0.3.0)

Added 21 December 2026, on branch `guardaid-interop-v0.3`: a neutral,
expectations-first test package in `guardaid-interop-v0.3/` asking whether
GUARDAID v0.3's existing cancellation-evidence mechanism (dispenser sealed
record plus claim query, no separate signed acknowledgement) satisfies the
evidence properties this project separates. Author: Arjun Garg. Hosting
research initiative: Agorail Labs — https://agorail.org. The frozen
expectations find that GUARDAID's mechanism satisfies most of the
properties; the run report against the local reference model records
20 of 20 cases passing. See `guardaid-interop-v0.3/README.md`.

## Running it

Python 3.11+, one runtime dependency (`cryptography`), pytest for tests.

```sh
python3 -m venv .venv && .venv/bin/pip install cryptography pytest
.venv/bin/python -m pytest -q
```

```sh
PYTHONPATH=src .venv/bin/python -m revocation_ack demo --out /tmp/ack-demo
PYTHONPATH=src .venv/bin/python -m revocation_ack verify \
    --jwks /tmp/ack-demo/jwks.json --ack /tmp/ack-demo/received.jwt \
    --audience client-a --nonce demo-nonce-1 --token synthetic-token-a
PYTHONPATH=src .venv/bin/python -m revocation_ack order \
    --jwks /tmp/ack-demo/jwks.json --received /tmp/ack-demo/received.jwt \
    --applied /tmp/ack-demo/applied.jwt --token synthetic-token-a \
    --execution-time 1015
# between received and applied
```

Scenarios: S1 revoke then use, rejected once applied. S2 the race, with
boundaries defined. S3 replay against another token, nonce or audience.
S4 tampering, wrong key, algorithm and typing confusion. S5 invalid and
foreign tokens under both options, plus the applied-acknowledgement
residue. S6 a client that ignores bodies, unchanged. S7 the two-hop
relay: the revoking client hands the artefacts to a second party, who
verifies and orders from them.

## Changes in 0.2.0

- **Each fact once.** The v0.1 event payload duplicated the claims
  (`received_at` = `toe`, `received_by` = `iss`, `requested_by` =
  `aud`, and the applied ack restated the receipt time). The payload
  now keeps only `state`, `token_reference` and `nonce`; times are
  read from `toe` according to state, and the received and applied
  acknowledgements are paired by `txn` and token reference.
- **Audience means the revoking client.** `aud` names the party the
  acknowledgement was issued to, not a later presenter — which is what
  makes the S7 relay verifiable by a resource owner or dispute handler
  without pretending the artefact was addressed to them.
- **Integer times.** `iat`, `toe`, the clock and execution times are
  whole seconds; float times are rejected, issuer- and verifier-side.
- `REQUIREMENTS.md` is now Arjun Garg's requirements text (version 0.1,
  10 December 2026), replacing the earlier one-page draft.

## Limits, stated plainly

One server, one resource server, one clock. Identifiers are counters, so
examples read well; a real server needs unguessable ones. No key rotation,
no discovery, no cascade to related tokens or the underlying grant, no
public clients, no sender-constrained tokens, no clock-skew allowance, and
no answer to who may collect an applied acknowledgement or for how long
the server must keep the record. The signature proves the server said it;
it does not prove the server's clock was right, or that the server did what
it said. Events that fall within the same second cannot be ordered from
these timestamps alone; see the open question on time precision and
sequence numbers in `REQUIREMENTS.md`.

Apache-2.0. Arjun Garg.

## Test vectors

`vectors/test-vectors-expanded.json` contains 33 experimental cases and setup information for the arrangement described in Appendix A of [draft-garg-oauth-revocation-acknowledgement-02](https://datatracker.ietf.org/doc/draft-garg-oauth-revocation-acknowledgement/02/). The export includes examples from the demonstration and additional constructed cases, with their origins identified. It is a companion to the original twelve-case export. The cases are for independent implementation experiments, not a conformance suite or evidence of interoperability. Expected results describe the pinned Python experiment; they settle none of the draft's open issues. The included private scalar, public verification key and credentials are synthetic public test material only; never use or trust them outside these experiments.
