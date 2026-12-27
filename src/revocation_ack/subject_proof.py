"""Subject-proof revocation (draft-radusch-oauth-subject-proof-04).

An in-process model of the Revocation section of subject-proof -04,
built from the public specification text only. It is deliberately
separate from the token-oriented RFC 7009 path in ``server.py``:

* a grant is a continuing authorization, not the set of its tokens
  (grant-identifier -01 terminology, as subject-proof -04 adopts it);
* revocation ends the grant itself, including when no token is live,
  and takes effect before the response;
* the response is uniform (HTTP 200) for every authenticated request,
  so the endpoint does not reveal which grants exist;
* the one exception is a temporary inability to determine the
  subject's grants, answered 503 independently of the selector;
* a signed acknowledgement, when requested, attests receipt of the
  request only (revocation-acknowledgement -04 grant-named form) and
  never whether the grant ended.

Modelling assumptions (explicit, not hidden): the subject proof token
is a live access token issued by this AS; the proven subject is that
token's subject. Verification steps 3 (caller binding) and 6
(non-delegated proof) are modelled since the 2026-12-27 addendum;
steps 2, 4 and 5 are modelled in their in-process form only, and
cryptographic token validation is out of scope. A refresh request in
progress when revocation is processed (Effect of Revocation) is not
modelled: this model is sequential. Synthetic identifiers and a test
signing key only; no transport, no sockets.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Callable

from cryptography.hazmat.primitives.asymmetric import ec

from . import jws
from .server import EVENT_URI, ManualClock

__all__ = ["SubjectProofServer", "SPResponse", "selector_digest"]


def selector_digest(issuer: str, dlg_id: str) -> str:
    """The grant-named receipt digest convention (issuer-scoped)."""
    presented = f"{issuer}|dlg_id|{dlg_id}".encode("utf-8")
    return "sha256:" + hashlib.sha256(presented).hexdigest()


@dataclass
class SPResponse:
    status: int
    receipt: str | None = None
    error: str | None = None


@dataclass
class _Grant:
    dlg_id: str
    subject: str
    client_id: str
    ended: bool = False
    tokens: set[str] = field(default_factory=set)


@dataclass
class _Token:
    value: str
    dlg_id: str
    subject: str
    client_id: str = ""
    delegated: bool = False
    revoked: bool = False


class SubjectProofServer:
    def __init__(
        self,
        *,
        issuer: str = "https://as.example.com",
        clients: dict[str, str] | None = None,
        signing_key: ec.EllipticCurvePrivateKey | None = None,
        kid: str = "test-key-1",
        clock: Callable[[], int] | None = None,
    ) -> None:
        self.issuer = issuer
        self.clients = dict(clients or {})
        self._key = signing_key or ec.generate_private_key(ec.SECP256R1())
        self.kid = kid
        self.clock = clock or ManualClock()
        self._grants: dict[str, _Grant] = {}
        self._tokens: dict[str, _Token] = {}
        self._counter = 0

    # -- setup ------------------------------------------------------------

    def _next(self, prefix: str) -> str:
        self._counter += 1
        return f"{prefix}-{self._counter:04d}"

    def create_grant(self, subject: str, client_id: str) -> str:
        dlg_id = self._next("dlg")
        self._grants[dlg_id] = _Grant(dlg_id=dlg_id, subject=subject,
                                      client_id=client_id)
        return dlg_id

    def jwks(self) -> dict[str, Any]:
        return {"keys": [jws.public_jwk(self._key, self.kid)]}

    # -- issuance and introspection ---------------------------------------

    def issue_token(self, dlg_id: str, *, delegated: bool = False) -> str | None:
        """Issue under a grant (any grant type, incl. later assertions).

        Returns None when the grant has ended or does not exist: an
        ended grant issues nothing, whatever the grant type.
        ``delegated`` marks a token issued under a grant that delegates
        the user's authority to an actor (or carrying an ``act``
        claim); such a token is never a subject proof (step 6).
        """
        grant = self._grants.get(dlg_id)
        if grant is None or grant.ended:
            return None
        value = self._next("tok")
        self._tokens[value] = _Token(value=value, dlg_id=dlg_id,
                                     subject=grant.subject,
                                     client_id=grant.client_id,
                                     delegated=delegated)
        grant.tokens.add(value)
        return value

    def state_snapshot(self) -> dict[str, Any]:
        """Semantic state of every grant and token, for comparisons."""
        return {
            "grants": {d: (g.subject, g.client_id, g.ended)
                       for d, g in sorted(self._grants.items())},
            "tokens": {v: (t.dlg_id, t.subject, t.client_id, t.delegated,
                           t.revoked)
                       for v, t in sorted(self._tokens.items())},
        }

    def introspect(self, token: str) -> dict[str, Any]:
        record = self._tokens.get(token)
        if record is None or record.revoked:
            return {"active": False}
        grant = self._grants.get(record.dlg_id)
        if grant is None or grant.ended:
            return {"active": False}
        return {"active": True}

    def grant_ended(self, dlg_id: str) -> bool:
        grant = self._grants.get(dlg_id)
        return bool(grant and grant.ended)

    # -- ordinary RFC 7009 path (unaffected by subject proofs) ------------

    def revoke_token_ordinary(self, client_id: str, client_secret: str,
                              token: str) -> SPResponse:
        if self.clients.get(client_id) != client_secret:
            return SPResponse(status=401, error="invalid_client")
        record = self._tokens.get(token)
        if record is not None:
            record.revoked = True
        return SPResponse(status=200)

    # -- subject-proof revocation (subject-proof -04, Revocation) ---------

    def revoke_subject_proof(
        self,
        client_id: str,
        client_secret: str,
        subject_proof_token: str | None,
        dlg_id: str | None,
        *,
        store_available: bool = True,
        ack_nonce: str | None = None,
    ) -> SPResponse:
        # Failed client authentication is an error (RFC 7009 2.2.1),
        # never the uniform 200, and produces no receipt.
        if self.clients.get(client_id) != client_secret:
            return SPResponse(status=401, error="invalid_client")

        # Temporary inability to determine the subject's grants: 503,
        # independent of whether dlg_id would have matched.
        if not store_available:
            return SPResponse(status=503, error="temporarily_unavailable")

        # Proof: a live token of this AS, usable by this caller. The
        # proven subject and the proof's own grant come from the AS's
        # records, never the request.
        proof = self._tokens.get(subject_proof_token or "")
        proof_valid = proof is not None and self._proof_usable(proof, client_id)

        if proof_valid and dlg_id:
            grant = self._grants.get(dlg_id)
            if grant is not None and self._may_end(grant, proof):
                # Effect before response: end the grant and revoke
                # every token issued under it, live or not.
                grant.ended = True
                for value in grant.tokens:
                    self._tokens[value].revoked = True

        receipt = None
        if ack_nonce is not None and dlg_id:
            receipt = self._issue_receipt(client_id, ack_nonce, dlg_id)
        return SPResponse(status=200, receipt=receipt)

    def _proof_usable(self, proof: _Token, client_id: str) -> bool:
        """Verification steps modelled here (subject-proof -04, S2).

        Live AS-issued token (steps 2/4, in-process form); issued to
        the authenticated caller (step 3); not a delegated token
        (step 6). The proven subject is the token's subject in the
        AS's own records (step 5).
        """
        return (
            not proof.revoked
            and not self.grant_ended(proof.dlg_id)
            and proof.client_id == client_id
            and not proof.delegated
        )

    def _may_end(self, grant: _Grant, proof: _Token) -> bool:
        """Selection and Processing step 4 for a usable proof."""
        return (
            grant.subject == proof.subject
            and grant.dlg_id != proof.dlg_id  # never the proof's own grant
            and not grant.ended
        )

    def _issue_receipt(self, client_id: str, nonce: str, dlg_id: str) -> str:
        now = int(self.clock())
        event = {
            "state": "received",
            "nonce": nonce,
            "target_type": "dlg_id",
            "target_digest": selector_digest(self.issuer, dlg_id),
        }
        claims = {
            "iss": self.issuer,
            "aud": client_id,
            "iat": now,
            "jti": self._next("jti"),
            "toe": now,
            "txn": self._next("txn"),
            "events": {EVENT_URI: event},
        }
        return jws.sign(claims, self._key, self.kid)
