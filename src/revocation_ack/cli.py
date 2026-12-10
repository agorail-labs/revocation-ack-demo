"""Command line: make a synthetic example, verify one, order an execution.

    python -m revocation_ack demo --out /tmp/ack-demo
    python -m revocation_ack verify --jwks /tmp/ack-demo/jwks.json \
        --ack /tmp/ack-demo/received.jwt --audience client-a \
        --nonce demo-nonce-1 --token synthetic-token-a
    python -m revocation_ack order --jwks /tmp/ack-demo/jwks.json \
        --received /tmp/ack-demo/received.jwt \
        --applied /tmp/ack-demo/applied.jwt \
        --token synthetic-token-a --execution-time 1015
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path
from urllib.parse import urlencode

from .server import MEDIA_TYPE, AuthorizationServer, ManualClock, token_reference
from .verify import VerificationError, classify, verify_acknowledgement


def _basic(client_id: str, secret: str) -> str:
    return "Basic " + base64.b64encode(f"{client_id}:{secret}".encode()).decode()


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8").strip()


def _jwks(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _reference(args: argparse.Namespace) -> str | None:
    if getattr(args, "token_reference", None):
        return args.token_reference
    if getattr(args, "token", None):
        return token_reference(args.token)
    return None


def _demo(args: argparse.Namespace) -> int:
    clock = ManualClock(1000)
    server = AuthorizationServer(
        clients={"client-a": "test-secret-a", "client-b": "test-secret-b"},
        clock=clock,
        propagation_delay=30,
        include_outcome=args.include_outcome,
    )
    server.issue_token("synthetic-token-a", "client-a")
    server.issue_token("synthetic-token-b", "client-b")
    response = server.handle(
        "POST", "/revoke",
        {"Authorization": _basic("client-a", "test-secret-a"), "Accept": MEDIA_TYPE},
        urlencode({"token": "synthetic-token-a", "ack_nonce": "demo-nonce-1"}),
    )
    received = verify_acknowledgement(response.body, server.jwks())
    clock.set(1030)
    applied = server.collect_applied(received.txn)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "jwks.json").write_text(json.dumps(server.jwks(), indent=2) + "\n")
    (out / "received.jwt").write_text(response.body + "\n")
    (out / "applied.jwt").write_text((applied or "") + "\n")
    print(f"synthetic example in {out}: received_at=1000 applied_at=1030 "
          f"txn={received.txn} token_reference={received.token_reference}")
    # Times are the toe of each acknowledgement, printed under their
    # meaningful names (v0.2).
    print(json.dumps({"header": received.header, "claims": received.claims}, indent=2))
    return 0


def _verify(args: argparse.Namespace) -> int:
    ack = verify_acknowledgement(
        _read(args.ack), _jwks(args.jwks), issuer=args.issuer,
        audience=args.audience, nonce=args.nonce, reference=_reference(args),
    )
    print(f"valid {ack.state} acknowledgement")
    print(f"  issuer        {ack.claims['iss']}")
    print(f"  audience      {ack.claims['aud']}")
    print(f"  txn           {ack.txn}")
    print(f"  token         {ack.token_reference}")
    if ack.received_at is not None:
        print(f"  received_at   {ack.received_at}")
    if ack.applied_at is not None:
        print(f"  applied_at    {ack.applied_at}")
    print(f"  iat / toe     {ack.claims['iat']} / {ack.claims['toe']}")
    return 0


def _order(args: argparse.Namespace) -> int:
    jwks = _jwks(args.jwks)
    received = verify_acknowledgement(_read(args.received), jwks)
    applied = verify_acknowledgement(_read(args.applied), jwks) if args.applied else None
    reference = _reference(args) or received.token_reference
    print(classify(args.execution_time, reference, received, applied))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="revocation-ack", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="write a synthetic JWKS and two acknowledgements")
    demo.add_argument("--out", required=True)
    demo.add_argument("--include-outcome", action="store_true",
                      help="option B: include an outcome field (not recommended)")
    demo.set_defaults(func=_demo)

    verify = sub.add_parser("verify", help="verify a kept acknowledgement")
    verify.add_argument("--jwks", required=True)
    verify.add_argument("--ack", required=True)
    verify.add_argument("--issuer")
    verify.add_argument("--audience")
    verify.add_argument("--nonce")
    verify.add_argument("--token", help="the token itself; hashed locally, never sent")
    verify.add_argument("--token-reference")
    verify.set_defaults(func=_verify)

    order = sub.add_parser("order", help="classify an execution time")
    order.add_argument("--jwks", required=True)
    order.add_argument("--received", required=True)
    order.add_argument("--applied")
    order.add_argument("--execution-time", type=int, required=True,
                       help="integer seconds since the epoch (v0.2)")
    order.add_argument("--token")
    order.add_argument("--token-reference")
    order.set_defaults(func=_order)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except VerificationError as exc:
        print(f"rejected: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
