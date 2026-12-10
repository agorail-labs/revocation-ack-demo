import base64
from urllib.parse import urlencode

import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from revocation_ack import MEDIA_TYPE, AuthorizationServer, ManualClock

# Fixed synthetic test key so examples are reproducible. Test only:
# it is in a test file, which is exactly where a real key must never be.
TEST_KEY = ec.derive_private_key(
    0x5EED5EED5EED5EED5EED5EED5EED5EED5EED5EED5EED5EED5EED5EED5EED5,
    ec.SECP256R1(),
)
CLIENTS = {"client-a": "test-secret-a", "client-b": "test-secret-b"}


def basic(client_id="client-a"):
    raw = f"{client_id}:{CLIENTS[client_id]}".encode()
    return "Basic " + base64.b64encode(raw).decode()


def make_server(clock, **kwargs):
    server = AuthorizationServer(
        clients=CLIENTS, signing_key=TEST_KEY, clock=clock,
        propagation_delay=30, **kwargs,
    )
    server.issue_token("synthetic-token-a", "client-a")
    server.issue_token("synthetic-token-b", "client-b")
    return server


def revoke(server, token="synthetic-token-a", client="client-a",
           nonce="nonce-1", accept=MEDIA_TYPE, **form):
    headers = {"Authorization": basic(client)}
    if accept is not None:
        headers["Accept"] = accept
    body = {"token": token, **form}
    if nonce is not None:
        body["ack_nonce"] = nonce
    return server.handle("POST", "/revoke", headers, urlencode(body))


@pytest.fixture
def clock():
    return ManualClock(1000)


@pytest.fixture
def server(clock):
    return make_server(clock)
