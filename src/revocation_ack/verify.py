"""Verifying a kept acknowledgement, and ordering an execution against it.

Verification is the profile's recipient processing, which RFC 8417
Section 3 requires a profile to specify: signature against the issuer's
JWKS, explicit typing, required claims, one event, the times agreeing
with each other, and the bindings the revoker cares about — audience,
nonce, token reference.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from . import jws
from .server import EVENT_URI

BEFORE_RECEIVED = "before received"
BETWEEN = "between received and applied"
AFTER_APPLIED = "after applied"
AFTER_RECEIVED_APPLIED_UNKNOWN = "after received, applied time unknown"


class VerificationError(ValueError):
    pass


@dataclass
class Acknowledgement:
    header: dict[str, Any]
    claims: dict[str, Any]
    event: dict[str, Any]

    @property
    def state(self) -> str:
        return self.event["state"]

    @property
    def received_at(self) -> float:
        return float(self.event["received_at"])

    @property
    def applied_at(self) -> float | None:
        value = self.event.get("applied_at")
        return None if value is None else float(value)

    @property
    def token_reference(self) -> str:
        return self.event["token_reference"]

    @property
    def txn(self) -> str:
        return self.claims["txn"]


def verify_acknowledgement(
    compact: str,
    jwks: dict[str, Any],
    *,
    issuer: str | None = None,
    audience: str | None = None,
    nonce: str | None = None,
    reference: str | None = None,
) -> Acknowledgement:
    try:
        header, claims = jws.verify(compact, jwks)
    except jws.JwsError as exc:
        raise VerificationError(str(exc)) from exc

    for claim in ("iss", "iat", "jti", "aud", "txn", "toe", "events"):
        if claim not in claims:
            raise VerificationError(f"missing claim {claim!r}")
    if "exp" in claims:
        # RFC 8417 section 2.2: a SET is historical. An acknowledgement
        # kept for a dispute must not expire.
        raise VerificationError("exp must not be present")
    events = claims["events"]
    if not isinstance(events, dict) or list(events) != [EVENT_URI]:
        raise VerificationError(f"events must contain exactly {EVENT_URI!r}")
    event = events[EVENT_URI]
    if not isinstance(event, dict):
        raise VerificationError("event payload must be a JSON object")
    for field_name in ("state", "token_reference", "received_at", "received_by",
                       "requested_by", "nonce"):
        if field_name not in event:
            raise VerificationError(f"missing event field {field_name!r}")
    if event["state"] not in ("received", "applied"):
        raise VerificationError(f"unknown state {event['state']!r}")
    if event["state"] == "applied" and "applied_at" not in event:
        raise VerificationError("an applied acknowledgement needs applied_at")

    # The duplicated times must agree: toe is the attested event time.
    attested = event["applied_at"] if event["state"] == "applied" else event["received_at"]
    if float(claims["toe"]) != float(attested):
        raise VerificationError("toe does not equal the attested event time")
    if float(claims["iat"]) < float(claims["toe"]):
        raise VerificationError("iat is before the event it attests")
    if event["state"] == "applied" and float(event["applied_at"]) < float(event["received_at"]):
        raise VerificationError("applied_at is before received_at")

    if issuer is not None and claims["iss"] != issuer:
        raise VerificationError(f"issuer {claims['iss']!r} is not {issuer!r}")
    if audience is not None and claims["aud"] != audience:
        raise VerificationError(f"audience {claims['aud']!r} is not {audience!r}")
    if nonce is not None and event["nonce"] != nonce:
        raise VerificationError("nonce does not bind this acknowledgement to the request")
    if reference is not None and event["token_reference"] != reference:
        raise VerificationError("token reference does not match")
    return Acknowledgement(header=header, claims=claims, event=event)


def classify(
    execution_time: float,
    reference: str,
    received: Acknowledgement,
    applied: Acknowledgement | None = None,
) -> str:
    """Where an execution falls against the kept acknowledgements.

    Boundaries: exactly at received_at is between (the request had been
    received); exactly at applied_at is after applied (the resource
    server knew). All times are only as comparable as the clocks that
    produced them — RFC 8417 Section 5.3: time by itself will not
    guarantee order.
    """
    if received.state != "received":
        raise VerificationError("the first acknowledgement must be the received one")
    if received.token_reference != reference:
        raise VerificationError("execution is for a different token reference")
    if applied is not None:
        if applied.state != "applied":
            raise VerificationError("the second acknowledgement must be the applied one")
        if applied.token_reference != reference or applied.txn != received.txn:
            raise VerificationError("acknowledgements are not for the same request")
        if applied.received_at != received.received_at:
            raise VerificationError("acknowledgements disagree on received_at")

    when = float(execution_time)
    if when < received.received_at:
        return BEFORE_RECEIVED
    if applied is None or applied.applied_at is None:
        return AFTER_RECEIVED_APPLIED_UNKNOWN
    if when < applied.applied_at:
        return BETWEEN
    return AFTER_APPLIED
