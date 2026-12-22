"""Grant identity vs approved-revision evidence evaluator.

SYNTHETIC, author-run, implementation-neutral model. Implements exactly the
semantics frozen in EXPECTATIONS.md (committed before this code).
No wire format is proposed; terms digests use canonical JSON + SHA-256 as
one unambiguous representation, not as a mandated encoding.
"""
import hashlib, json

ESTABLISHED = "ESTABLISHED"
NOT_ESTABLISHED = "NOT_ESTABLISHED"
INDETERMINATE = "INDETERMINATE"


def terms_digest(terms: dict) -> str:
    canon = json.dumps(terms, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(canon).hexdigest()


def make_evidence(kind, iss, grant_id, terms=None, approver=None, digest_override=None):
    ev = {"kind": kind, "iss": iss, "grant_id": grant_id, "approver": approver}
    if kind == "REV_BOUND":
        ev["terms_digest"] = digest_override if digest_override is not None else terms_digest(terms)
    return ev


def q_app(evidence, iss, grant_id, terms, approver=None):
    """Does evidence establish that `terms` (a revision) was approved for (iss, grant_id)?"""
    if evidence is None or evidence.get("kind") == "UNAVAILABLE":
        return INDETERMINATE, "approval evidence unavailable/unverifiable; approval is neither established nor disproven"
    if evidence["iss"] != iss or evidence["grant_id"] != grant_id:
        return NOT_ESTABLISHED, "evidence names a different (iss, grant_id); identical terms do not transfer approval across grants or issuers"
    if evidence["kind"] == "ID_ONLY":
        return INDETERMINATE, "evidence binds the identifier only; it does not pin which terms were approved"
    # REV_BOUND
    if approver is not None and evidence.get("approver") != approver:
        return NOT_ESTABLISHED, "evidence approver does not match the recorded approver"
    if evidence["terms_digest"] != terms_digest(terms):
        return NOT_ESTABLISHED, "evidence is bound to a different revision of the terms"
    return ESTABLISHED, "evidence binds (iss, grant_id) to this exact terms revision"


def q_eff(evidence, grant_record, terms_now):
    """Does evidence establish current effective authorization?
    grant_record: dict with iss, grant_id, state in {active, narrowed, revoked},
    and current_terms. Approval evidence alone never establishes current
    effect after a state change; the AS's current record decides effect."""
    iss, gid = grant_record["iss"], grant_record["grant_id"]
    if grant_record["state"] == "revoked":
        return NOT_ESTABLISHED, "grant is revoked; earlier approval does not imply any terms remain effective"
    verdict, why = q_app(evidence, iss, gid, terms_now, approver=grant_record.get("approver"))
    if verdict == ESTABLISHED:
        return ESTABLISHED, "approved revision is the revision currently in effect: " + why
    if verdict == INDETERMINATE:
        return INDETERMINATE, "current terms are not pinned by approval evidence: " + why
    return INDETERMINATE, ("approval evidence covers an earlier revision, not the current "
                           "terms; whether the current terms were approved is indeterminate "
                           "from this evidence alone")
