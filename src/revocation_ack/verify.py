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


# Event-payload fields removed in v0.2: each duplicated a claim.
_REMOVED_EVENT_FIELDS = ("received_at", "received_by", "requested_by", "applied_at")


def _is_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass
class Acknowledgement:
    header: dict[str, Any]
    claims: dict[str, Any]
    event: dict[str, Any]

    @property
    def state(self) -> str:
        return self.event["state"]

    @property
    def attested_at(self) -> int:
        """toe: receipt time for "received", applied time for "applied"."""
        return int(self.claims["toe"])

    @property
    def received_at(self) -> int | None:
        """The receipt time, on the received acknowledgement only."""
        return self.attested_at if self.state == "received" else None

    @property
    def applied_at(self) -> int | None:
        """The applied time, on the applied acknowledgement only."""
        return self.attested_at if self.state == "applied" else None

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
    for field_name in ("state", "token_reference", "nonce"):
        if field_name not in event:
            raise VerificationError(f"missing event field {field_name!r}")
    for field_name in _REMOVED_EVENT_FIELDS:
        if field_name in event:
            raise VerificationError(
                f"event field {field_name!r} was removed in v0.2; the fact is a claim")
    if event["state"] not in ("received", "applied"):
        raise VerificationError(f"unknown state {event['state']!r}")

    # v0.2: NumericDate values are integers, and toe is the one time.
    for claim in ("iat", "toe"):
        if not _is_integer(claims[claim]):
            raise VerificationError(f"{claim} must be an integer NumericDate")
    if claims["iat"] < claims["toe"]:
        raise VerificationError("iat is before the event it attests")

    if issuer is not None and claims["iss"] != issuer:
        raise VerificationError(f"issuer {claims['iss']!r} is not {issuer!r}")
    # aud names the revoking client the acknowledgement was issued to,
    # not whoever presents it now. A third party verifying a relayed
    # acknowledgement passes the revoking client it expects; presenter
    # identity is out of band and is not a claim (v0.2, scenario S7).
    if audience is not None and claims["aud"] != audience:
        raise VerificationError(f"audience {claims['aud']!r} is not {audience!r}")
    if nonce is not None and event["nonce"] != nonce:
        raise VerificationError("nonce does not bind this acknowledgement to the request")
    if reference is not None and event["token_reference"] != reference:
        raise VerificationError("token reference does not match")
    return Acknowledgement(header=header, claims=claims, event=event)


def classify(
    execution_time: int,
    reference: str,
    received: Acknowledgement,
    applied: Acknowledgement | None = None,
) -> str:
    """Where an execution falls against the kept acknowledgements.

    Times come from `toe`: the received acknowledgement's toe is the
    receipt time, the applied one's is the applied time, and the two are
    paired by `txn` and token reference (v0.2: the applied
    acknowledgement no longer restates the receipt time).

    Boundaries: exactly at the receipt time is between (the request had
    been received); exactly at the applied time is after applied (the
    resource server knew). All times are only as comparable as the
    clocks that produced them — RFC 8417 Section 5.3: time by itself
    will not guarantee order.
    """
    if not _is_integer(execution_time):
        raise VerificationError("execution time must be an integer")
    if received.state != "received":
        raise VerificationError("the first acknowledgement must be the received one")
    if received.token_reference != reference:
        raise VerificationError("execution is for a different token reference")
    received_at = received.received_at
    assert received_at is not None
    applied_at: int | None = None
    if applied is not None:
        if applied.state != "applied":
            raise VerificationError("the second acknowledgement must be the applied one")
        if applied.token_reference != reference or applied.txn != received.txn:
            raise VerificationError("acknowledgements are not for the same request")
        applied_at = applied.applied_at
        assert applied_at is not None
        if applied_at < received_at:
            raise VerificationError("applied time is before the receipt time")

    when = execution_time
    if when < received_at:
        return BEFORE_RECEIVED
    if applied_at is None:
        return AFTER_RECEIVED_APPLIED_UNKNOWN
    if when < applied_at:
        return BETWEEN
    return AFTER_APPLIED
