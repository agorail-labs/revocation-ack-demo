"""Minimal JWS compact serialisation for ES256 only.

Elliptic-curve operations come from ``cryptography``; this module only
does base64url, JSON, and the DER-to-raw signature conversion JWS needs.
The verifier side deliberately accepts one algorithm and one key type:
an acknowledgement profile that negotiates algorithms invites confusion.
"""

from __future__ import annotations

import base64
import json
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import (
    decode_dss_signature,
    encode_dss_signature,
)

ALG = "ES256"
TYP = "secevent+jwt"
_CURVE = ec.SECP256R1()
_COORD_LEN = 32


class JwsError(ValueError):
    pass


def b64u_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64u_decode(text: str) -> bytes:
    if not isinstance(text, str):
        raise JwsError("base64url value is not a string")
    padded = text + "=" * (-len(text) % 4)
    try:
        return base64.urlsafe_b64decode(padded.encode("ascii"))
    except Exception as exc:  # binascii.Error, UnicodeEncodeError
        raise JwsError("invalid base64url") from exc


def _json_bytes(value: dict[str, Any]) -> bytes:
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode("utf-8")


def sign(claims: dict[str, Any], key: ec.EllipticCurvePrivateKey, kid: str) -> str:
    header = {"alg": ALG, "typ": TYP, "kid": kid}
    signing_input = f"{b64u_encode(_json_bytes(header))}.{b64u_encode(_json_bytes(claims))}"
    der = key.sign(signing_input.encode("ascii"), ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    raw = r.to_bytes(_COORD_LEN, "big") + s.to_bytes(_COORD_LEN, "big")
    return f"{signing_input}.{b64u_encode(raw)}"


def public_jwk(key: ec.EllipticCurvePrivateKey, kid: str) -> dict[str, Any]:
    numbers = key.public_key().public_numbers()
    return {
        "kty": "EC",
        "crv": "P-256",
        "x": b64u_encode(numbers.x.to_bytes(_COORD_LEN, "big")),
        "y": b64u_encode(numbers.y.to_bytes(_COORD_LEN, "big")),
        "kid": kid,
        "use": "sig",
        "alg": ALG,
    }


def _public_key_from_jwk(jwk: dict[str, Any]) -> ec.EllipticCurvePublicKey:
    if jwk.get("kty") != "EC" or jwk.get("crv") != "P-256":
        raise JwsError("JWKS key is not an EC P-256 key")
    try:
        x = int.from_bytes(b64u_decode(jwk["x"]), "big")
        y = int.from_bytes(b64u_decode(jwk["y"]), "big")
    except (KeyError, TypeError) as exc:
        raise JwsError("JWKS key is missing coordinates") from exc
    return ec.EllipticCurvePublicNumbers(x, y, _CURVE).public_key()


def decode_unverified(compact: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Header and claims without any trust. For display and tests only."""
    parts = compact.strip().split(".")
    if len(parts) != 3:
        raise JwsError("a JWS compact serialisation has three parts")
    try:
        header = json.loads(b64u_decode(parts[0]))
        claims = json.loads(b64u_decode(parts[1]))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise JwsError("header or claims are not JSON") from exc
    if not isinstance(header, dict) or not isinstance(claims, dict):
        raise JwsError("header and claims must be JSON objects")
    return header, claims


def verify(compact: str, jwks: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Verify typ, alg, kid and signature. Returns (header, claims)."""
    compact = compact.strip()
    header, claims = decode_unverified(compact)
    if header.get("typ") != TYP:
        raise JwsError(f"typ must be {TYP!r}, got {header.get('typ')!r}")
    if header.get("alg") != ALG:
        raise JwsError(f"alg must be {ALG!r}, got {header.get('alg')!r}")
    kid = header.get("kid")
    keys = [k for k in jwks.get("keys", []) if k.get("kid") == kid]
    if len(keys) != 1:
        raise JwsError(f"JWKS does not contain exactly one key with kid {kid!r}")
    signing_input, _, signature = compact.rpartition(".")
    raw = b64u_decode(signature)
    if len(raw) != 2 * _COORD_LEN:
        raise JwsError("ES256 signature must be 64 bytes")
    r = int.from_bytes(raw[:_COORD_LEN], "big")
    s = int.from_bytes(raw[_COORD_LEN:], "big")
    try:
        _public_key_from_jwk(keys[0]).verify(
            encode_dss_signature(r, s),
            signing_input.encode("ascii"),
            ec.ECDSA(hashes.SHA256()),
        )
    except InvalidSignature as exc:
        raise JwsError("signature does not verify") from exc
    return header, claims
