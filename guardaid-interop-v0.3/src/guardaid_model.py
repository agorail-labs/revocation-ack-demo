"""Reference MODEL of the GUARDAID v0.3 cancellation-evidence mechanism.

This is a model, built from draft-martinez-guardaid-00 and the VITRIXY
list answers of 21 Dec 2026. It is NOT GUARDAID, not VITRIXY code, and
makes no conformance claim about any real implementation.

Mechanism modelled: a cancellation signed with the mandate key
(draft-00 section 9.5) is received by the dispenser, which verifies the
signature against the mandate's signer (sections 7.6/9.5), stops issuing
tickets (section 7.4/7.6), and keeps the cancellation as received, with
its receipt time, in a log sealed per period (v0.3 answer 8; section
11.5 record form: no chain field, Merkle period seal, inclusion proofs).
The principal consults the record through a claim query (21 Dec 2026,
11:00 UTC message). There is no separate signed acknowledgement.
Tickets issued before a cancellation still run at the service, which
signs an execution result naming the mandate hash (sections 7.6, 11.3).

Standard library only. Ed25519 is the RFC 8032 reference construction
over hashlib, so signature verification is real public-key verification.
Synthetic test keys and data only.
"""
import hashlib, json

# --- Ed25519 (RFC 8032 reference construction) ---------------------------
_b = 256; _q = 2**255 - 19; _l = 2**252 + 27742317777372353535851937790883648493
def _H(m): return hashlib.sha512(m).digest()
def _expmod(b, e, m):
    return pow(b, e, m)
def _inv(x): return pow(x, _q-2, _q)
_d = -121665 * _inv(121666) % _q
_I = _expmod(2, (_q-1)//4, _q)
def _xrecover(y):
    xx = (y*y-1) * _inv(_d*y*y+1)
    x = _expmod(xx, (_q+3)//8, _q)
    if (x*x - xx) % _q != 0: x = (x*_I) % _q
    if x % 2 != 0: x = _q-x
    return x
_By = 4 * _inv(5) % _q; _Bx = _xrecover(_By); _B = [_Bx % _q, _By % _q]
def _edwards(P, Q):
    x1, y1 = P; x2, y2 = Q
    return [ (x1*y2+x2*y1)*_inv(1+_d*x1*x2*y1*y2) % _q, (y1*y2+x1*x2)*_inv(1-_d*x1*x2*y1*y2) % _q ]
def _scalarmult(P, e):
    if e == 0: return [0, 1]
    Q = _scalarmult(P, e//2); Q = _edwards(Q, Q)
    if e & 1: Q = _edwards(Q, P)
    return Q
def _encodeint(y):
    bits = [(y >> i) & 1 for i in range(_b)]
    return bytes(sum(bits[i*8+j] << j for j in range(8)) for i in range(_b//8))
def _encodepoint(P):
    x, y = P; bits = [(y >> i) & 1 for i in range(_b-1)] + [x & 1]
    return bytes(sum(bits[i*8+j] << j for j in range(8)) for i in range(_b//8))
def _bit(h, i): return (h[i//8] >> (i % 8)) & 1
def _publickey(seed32):
    h = _H(seed32); a = 2**(_b-2) + sum(2**i * _bit(h, i) for i in range(3, _b-2))
    return _encodepoint(_scalarmult(_B, a)), a
def _Hint(m):
    h = _H(m); return sum(2**i * _bit(h, i) for i in range(2*_b))
def sign(seed32, msg):
    pk, a = _publickey(seed32); h = _H(seed32)
    r = _Hint(h[_b//8:_b//4] + msg); R = _scalarmult(_B, r)
    S = (r + _Hint(_encodepoint(R) + pk + msg) * a) % _l
    return _encodepoint(R) + _encodeint(S), pk
def _decodeint(s):
    return sum(2**i * _bit(s, i) for i in range(_b))
def _decodepoint(s):
    y = sum(2**i * _bit(s, i) for i in range(_b-1)); x = _xrecover(y)
    if x & 1 != _bit(s, _b-1): x = _q - x
    return [x, y]
def _isoncurve(P):
    x, y = P; return (-x*x + y*y - 1 - _d*x*x*y*y) % _q == 0
def verify(pk, msg, sig):
    if len(sig) != 64: return False
    R = _decodepoint(sig[:32]); A = _decodepoint(pk); S = _decodeint(sig[32:])
    if S >= _l or not _isoncurve(R) or not _isoncurve(A): return False
    h = _Hint(sig[:32] + pk + msg)
    return _scalarmult(_B, S) == _edwards(R, _scalarmult(A, h))

# --- Canonical helpers ----------------------------------------------------
def canon(obj): return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
def sha(b): return hashlib.sha256(b).hexdigest()

# --- Actors ---------------------------------------------------------------
class Dispenser:
    """Keeps the mandate balance, issues tickets, receives cancellations,
    keeps the sealed-per-period log, answers the claim query."""
    def __init__(self, mandate, mandate_ref, principal_pk, seal_seed):
        self.mandate, self.mandate_ref, self.principal_pk = mandate, mandate_ref, principal_pk
        self.seal_seed = seal_seed; _, self.seal_pk = sign(seal_seed, b"")[:1], _publickey(seal_seed)[0]
        self.cancelled_at = None; self.seq = 0; self.spent_actions = set()
        self.entries = []; self.sealed = {}; self.open_period = 1
        self.query_available = True; self.completed = []
    # tickets
    def request_ticket(self, action, t):
        if self.cancelled_at is not None:
            return None  # section 7.4 / 13.2: no ticket after valid cancellation
        if action in self.spent_actions: return None
        self.seq += 1; self.spent_actions.add(action)
        ticket = {"ticket_id": f"T{self.seq}", "seq": self.seq, "mandate_ref": self.mandate_ref,
                  "action_hash": sha(action.encode()), "issued_at": t, "expiry": min(t+60, self.mandate["expiry"])}
        self.entries.append({"type": "ticket issued", "ticket_id": ticket["ticket_id"],
                             "grant_ref": self.mandate["grant_ref"], "time": t, "action_hash": ticket["action_hash"]})
        return ticket
    # cancellations
    def receive_cancellation(self, package_bytes, sig, t):
        """package_bytes: canonical cancellation payload {1:version,2:mandate_ref,3:time}
        modelled as JSON with those keys. Returns entry or unprocessed record."""
        try: payload = json.loads(package_bytes)
        except Exception: payload = None
        if payload is None or "2" not in payload:
            entry = {"type": "unprocessed request", "ticket_id": None,
                     "grant_ref": (payload or {}).get("2"), "time": t, "action_hash": None,
                     "raw_package_hex": package_bytes.hex(),
                     "refusal_reason": "missing: mandate/grant reference (field 2); present: " +
                                       (", ".join(sorted((payload or {}).keys())) or "no parseable fields")}
            self.entries.append(entry); return entry
        if not verify(self.principal_pk, package_bytes, sig):
            entry = {"type": "unprocessed request", "ticket_id": None, "grant_ref": payload["2"],
                     "time": t, "action_hash": None, "raw_package_hex": package_bytes.hex(),
                     "refusal_reason": "signature does not verify against the mandate signer"}
            self.entries.append(entry); return entry
        self.cancelled_at = t
        entry = {"type": "cancellation received", "ticket_id": None, "grant_ref": self.mandate["grant_ref"], "mandate_ref": payload["2"],
                 "time": t, "action_hash": None, "raw_package_hex": package_bytes.hex()}
        self.entries.append(entry); return entry
    # record / sealing (answer 8; section 11.5 form)
    def seal_period(self, period=None):
        period = period or self.open_period
        if period in self.sealed: return None  # closed period is immutable
        leaves = [hashlib.sha256(b"\x00" + canon(e)).digest() for e in self.entries]
        root = _merkle(leaves)
        seal_body = {"record": "dispenser-log", "period": period, "merkle_root": root.hex(),
                     "entries": len(self.entries)}
        sig, _ = sign(self.seal_seed, canon(seal_body))
        self.sealed[period] = {"body": seal_body, "sig_hex": sig.hex(), "entries_snapshot": list(self.entries)}
        self.open_period += 1
        return self.sealed[period]
    def claim_query(self, grant_ref, requester_pk):
        """Evidence available only through the dispenser. Returns an export
        or a uniform not-found shape; raises when the channel is down."""
        if not self.query_available: raise ConnectionError("claim query unavailable")
        if requester_pk != self.principal_pk: return {"result": "not_found"}
        period = max(self.sealed) if self.sealed else None
        if period is None: return {"result": "not_found"}
        snap = self.sealed[period]["entries_snapshot"]
        for i, e in enumerate(snap):
            if e["grant_ref"] == grant_ref and e["type"] == "cancellation received":
                leaves = [hashlib.sha256(b"\x00" + canon(x)).digest() for x in snap]
                return {"result": "found", "entry": e, "inclusion_proof": _proof(leaves, i),
                        "seal": self.sealed[period], "principal_pseudonym": self.mandate["principal"]}
        return {"result": "not_found"}

def _merkle(leaves):
    if not leaves: return hashlib.sha256(b"").digest()
    level = leaves
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            if i+1 < len(level): nxt.append(hashlib.sha256(b"\x01" + level[i] + level[i+1]).digest())
            else: nxt.append(level[i])  # odd node promoted
        level = nxt
    return level[0]
def _proof(leaves, idx):
    proof, level, i = [], leaves, idx
    while len(level) > 1:
        if i % 2 == 1: proof.append({"side": "left", "hash": level[i-1].hex()})
        elif i+1 < len(level): proof.append({"side": "right", "hash": level[i+1].hex()})
        nxt = []
        for j in range(0, len(level), 2):
            nxt.append(hashlib.sha256(b"\x01" + level[j] + level[j+1]).digest() if j+1 < len(level) else level[j])
        level, i = nxt, i//2
    return proof

def verify_export(export, seal_pk):
    """Independent verification, offline: seal signature + inclusion proof.
    Returns True/False. No call to the dispenser."""
    seal = export["seal"]
    if not verify(seal_pk, canon(seal["body"]), bytes.fromhex(seal["sig_hex"])): return False
    node = hashlib.sha256(b"\x00" + canon(export["entry"])).digest()
    for step in export["inclusion_proof"]:
        sib = bytes.fromhex(step["hash"])
        node = hashlib.sha256(b"\x01" + (sib + node if step["side"] == "left" else node + sib)).digest()
    return node.hex() == seal["body"]["merkle_root"]

class Service:
    """Never receives a cancellation (corrected answers 2/7/9). Executes
    tickets it holds; signs the execution result naming the mandate."""
    def __init__(self, seed): self.seed = seed; self.executed = []
    def execute(self, ticket, t):
        if ticket["ticket_id"] in self.executed: return {"outcome": "duplicate", "ticket_id": ticket["ticket_id"]}
        self.executed.append(ticket["ticket_id"])
        body = {"ticket_id": ticket["ticket_id"], "mandate_ref": ticket["mandate_ref"],
                "outcome": "executed", "time": t}
        sig, _ = sign(self.seed, canon(body))
        return {**body, "sig_hex": sig.hex()}
