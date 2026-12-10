"""A minimal RFC 7009 authorization server that can acknowledge receipt.

In-process only: ``handle`` takes a method, path, headers and a
form-encoded body and returns a response object. There is no socket and
no transport, so nothing here relaxes RFC 7009 Section 2's requirement
that a real revocation endpoint be HTTPS.

The claim an acknowledgement makes is deliberately small: this request
was received, by this server, at this time. It does not claim the token
existed, belonged to the caller, or that revocation is complete anywhere
else. See docs/GOVERNING_TEXT.md for the text this is built against.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from dataclasses import dataclass, field
from typing import Any, Callable
from urllib.parse import parse_qsl

from cryptography.hazmat.primitives.asymmetric import ec

from . import jws

EVENT_URI = "urn:example:oauth:revocation-acknowledgement"
MEDIA_TYPE = "application/secevent+jwt"
NONCE_PARAMETER = "ack_nonce"
_TOKEN_REF_DOMAIN = b"urn:example:oauth:revocation-acknowledgement:token-reference\x00"


def token_reference(token: str) -> str:
    """A domain-separated SHA-256 reference to a token. Never the token.

    Anyone holding the token can recompute this; anyone who does not
    learns nothing usable, provided tokens are high-entropy. A real
    profile would have to settle the construction, and whether a keyed
    hash with a published verification route is better. See
    REQUIREMENTS.md.
    """
    digest = hashlib.sha256(_TOKEN_REF_DOMAIN + token.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def _integer_time(when: float) -> int:
    """NumericDate values in this profile are integers (v0.2)."""
    value = int(when)
    if isinstance(when, bool) or value != when:
        raise ValueError(f"time {when!r} is not a whole second")
    return value


class ManualClock:
    """An injected clock producing integer times. Tests move time;
    nothing sleeps."""

    def __init__(self, start: int = 1000) -> None:
        self._now = _integer_time(start)

    def __call__(self) -> int:
        return self._now

    def set(self, when: int) -> None:
        self._now = _integer_time(when)

    def advance(self, seconds: int) -> None:
        self._now += _integer_time(seconds)


@dataclass
class Response:
    status: int
    headers: dict[str, str] = field(default_factory=dict)
    body: str = ""


@dataclass
class _Token:
    client_id: str
    token_type: str
    received_at: int | None = None
    applied_at: int | None = None


@dataclass
class _Request:
    txn: str
    client_id: str
    reference: str
    nonce: str
    received_at: int
    applied_at: int | None  # set only where a revocation took effect
    outcome: str


def _wants_acknowledgement(accept: str | None) -> bool:
    """True only on an explicit ask. A wildcard is not asking."""
    if not accept:
        return False
    for part in accept.split(","):
        media = part.split(";")[0].strip().lower()
        if media == MEDIA_TYPE:
            return True
    return False


class AuthorizationServer:
    def __init__(
        self,
        *,
        issuer: str = "https://as.example.com",
        clients: dict[str, str] | None = None,
        signing_key: ec.EllipticCurvePrivateKey | None = None,
        kid: str = "test-key-1",
        clock: Callable[[], int] | None = None,
        propagation_delay: int = 30,
        include_outcome: bool = False,
    ) -> None:
        self.issuer = issuer
        self.clients = dict(clients or {})
        # Test key, generated locally if not supplied. Never a real key.
        self._key = signing_key or ec.generate_private_key(ec.SECP256R1())
        self.kid = kid
        self.clock = clock or ManualClock()
        self.propagation_delay = _integer_time(propagation_delay)
        # Option A (receipt only) is the default. Option B adds an
        # outcome field and, with it, an oracle; see README.md.
        self.include_outcome = include_outcome
        self._tokens: dict[str, _Token] = {}
        self._requests: dict[str, _Request] = {}
        self._counter = 0

    # -- setup and discovery -------------------------------------------------

    def issue_token(self, token: str, client_id: str, token_type: str = "access_token") -> None:
        self._tokens[token] = _Token(client_id=client_id, token_type=token_type)

    def jwks(self) -> dict[str, Any]:
        return {"keys": [jws.public_jwk(self._key, self.kid)]}

    def _next_id(self, prefix: str) -> str:
        # Deterministic so tests and examples are readable. A real server
        # must use unguessable identifiers; a counter would leak volume
        # and let one client guess another's txn.
        self._counter += 1
        return f"{prefix}-{self._counter:04d}"

    # -- the simulated resource server --------------------------------------

    def resource_server_accepts(self, token: str) -> bool:
        """What a resource server that learns late would do right now."""
        record = self._tokens.get(token)
        if record is None:
            return False
        return record.applied_at is None or self.clock() < record.applied_at

    # -- RFC 7009 ------------------------------------------------------------

    def handle(self, method: str, path: str, headers: dict[str, str], body: str = "") -> Response:
        if path != "/revoke":
            return Response(404)
        if method.upper() != "POST":
            return Response(405, {"Allow": "POST"})
        headers = {k.lower(): v for k, v in headers.items()}
        form = dict(parse_qsl(body, keep_blank_values=True))
        return self._revoke(headers, form)

    def _authenticate(self, headers: dict[str, str]) -> str | None:
        auth = headers.get("authorization", "")
        if not auth.lower().startswith("basic "):
            return None
        try:
            decoded = base64.b64decode(auth[6:], validate=True).decode("utf-8")
        except Exception:
            return None
        client_id, sep, secret = decoded.partition(":")
        expected = self.clients.get(client_id)
        if not sep or expected is None or not hmac.compare_digest(secret, expected):
            return None
        return client_id

    @staticmethod
    def _error(status: int, error: str, description: str) -> Response:
        return Response(
            status,
            {"Content-Type": "application/json"},
            json.dumps({"error": error, "error_description": description}),
        )

    def _revoke(self, headers: dict[str, str], form: dict[str, str]) -> Response:
        client_id = self._authenticate(headers)
        if client_id is None:
            return self._error(401, "invalid_client", "client authentication failed")
        token = form.get("token")
        if not token:
            return self._error(400, "invalid_request", "token is required")
        # token_type_hint is accepted and ignored, valid or not, as
        # RFC 7009 sections 2.1 and 2.2 allow: one store, searched whole.
        wants_ack = _wants_acknowledgement(headers.get("accept"))
        nonce = form.get(NONCE_PARAMETER, "")
        if wants_ack and not nonce:
            # Refuse before revoking: a client that asked for evidence
            # must not lose the token and the evidence in one request.
            return self._error(
                400,
                "invalid_request",
                f"{NONCE_PARAMETER} is required when an acknowledgement is requested",
            )

        now = _integer_time(self.clock())
        record = self._tokens.get(token)
        own = record is not None and record.client_id == client_id
        applied_at: int | None = None
        if own and record.received_at is None:
            # Invalidation at this server is immediate (RFC 7009 2.1);
            # only the simulated resource server's knowledge lags.
            record.received_at = now
            record.applied_at = now + self.propagation_delay
            applied_at = record.applied_at
        request = _Request(
            txn=self._next_id("txn"),
            client_id=client_id,
            reference=token_reference(token),
            nonce=nonce,
            received_at=now,
            applied_at=applied_at,
            # Collapsed on purpose: unknown and another client's token
            # are the same value, so option B leaks as little as an
            # outcome field can. It still leaks; see README.md.
            outcome="token_revoked" if own else "no_action",
        )
        self._requests[request.txn] = request

        if not wants_ack:
            # Plain RFC 7009: the status code is the whole answer.
            return Response(200)
        return Response(
            200,
            {"Content-Type": MEDIA_TYPE},
            self._acknowledgement(request, state="received"),
        )

    # -- acknowledgements ----------------------------------------------------

    def collect_applied(self, txn: str) -> str | None:
        """The optional second acknowledgement, once the resource server
        has learned of the revocation. None before then, and None where
        no revocation took effect — which is itself outcome-bearing, and
        is flagged as such rather than smoothed over."""
        request = self._requests.get(txn)
        if request is None or request.applied_at is None:
            return None
        if self.clock() < request.applied_at:
            return None
        return self._acknowledgement(request, state="applied")

    def _acknowledgement(self, request: _Request, *, state: str) -> str:
        # v0.2: each fact appears once. The claims carry iss (the server
        # that received the request), aud (the revoking client the
        # acknowledgement is issued to) and toe (the time of the event
        # attested: receipt for "received", applied for "applied"). The
        # event payload keeps only what is event-specific.
        event: dict[str, Any] = {
            "state": state,
            "token_reference": request.reference,
            "nonce": request.nonce,
        }
        toe = request.received_at
        if state == "applied":
            assert request.applied_at is not None
            toe = request.applied_at
        if self.include_outcome:
            event["outcome"] = request.outcome
        claims = {
            "iss": self.issuer,
            "iat": _integer_time(self.clock()),
            "jti": self._next_id("ack"),
            "aud": request.client_id,
            "txn": request.txn,
            "toe": toe,
            "events": {EVENT_URI: event},
        }
        return jws.sign(claims, self._key, self.kid)
