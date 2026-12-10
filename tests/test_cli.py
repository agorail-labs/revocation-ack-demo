"""The CLI a revoker would actually use on a kept artefact."""

import json

from revocation_ack.cli import main


def test_demo_verify_order(tmp_path, capsys):
    out = tmp_path / "example"
    assert main(["demo", "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert "urn:example:oauth:revocation-acknowledgement" in printed
    assert "synthetic-token-a" not in printed.split("{", 1)[1]  # not in the SET

    assert main(["verify", "--jwks", str(out / "jwks.json"),
                 "--ack", str(out / "received.jwt"), "--audience", "client-a",
                 "--nonce", "demo-nonce-1", "--token", "synthetic-token-a"]) == 0
    assert "valid received acknowledgement" in capsys.readouterr().out

    assert main(["order", "--jwks", str(out / "jwks.json"),
                 "--received", str(out / "received.jwt"),
                 "--applied", str(out / "applied.jwt"),
                 "--token", "synthetic-token-a",
                 "--execution-time", "1015"]) == 0
    assert capsys.readouterr().out.strip() == "between received and applied"

    # Wrong nonce: rejected, non-zero exit, nothing on stdout to mistake
    # for a verdict.
    assert main(["verify", "--jwks", str(out / "jwks.json"),
                 "--ack", str(out / "received.jwt"), "--nonce", "other"]) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and "rejected" in captured.err


def test_demo_jwks_is_a_public_key_only(tmp_path):
    out = tmp_path / "example"
    main(["demo", "--out", str(out)])
    key = json.loads((out / "jwks.json").read_text())["keys"][0]
    assert key["kty"] == "EC" and "d" not in key
