"""Credential-scoped audit bridge for the explicitly enrolled Linux lab only.

The control request is unchanged. Its single-use (run, window) connects the
policy incident to the actuator's durable pending record, including after exit.
"""
import json
import re
import uuid
from contextlib import closing

from . import storage

POLICY_EVENTS = {"decision", "proposal_rejected", "lease_request", "lease_result", "transport_failure"}
TRANSITIONS = {
    "attempt": {"lease_request"},
    "verified": {"attempt"},
    "unconfirmed": {"attempt"},
    "aborted": {"attempt"},
    "restored": {"attempt", "verified"},
    "restore_failed": {"attempt", "verified"},
    "review_denied": {"verified", "restore_failed", "review_denied"},
    "review": {"verified", "restore_failed", "review_denied", "review_failed"},
    "reconciled": {"review"},
    "review_failed": {"review"},
}
KEY = re.compile("[a-f0-9]{32}")
STAMP = re.compile("[1-9][0-9]{0,18}")


def publish(kind, details):
    """Commit the policy decision and admission intent independently of local storage."""
    from . import audit_ipc

    fields = dict(details)
    if kind == "decision":
        decision = fields.pop("decision")
        if decision["incident_id"] != fields["incident_id"]:
            raise ValueError("different decision")
        fields.update(source_ns=decision["source_ns"], outcome=decision["outcome"],
                      resource=decision["resource"], value=decision["value"],
                      pid=decision["pid"], start_ticks=decision["start_ticks"])
    elif kind == "lease_request":
        fields.pop("request")
    elif kind == "lease_result":
        fields.pop("request", None)
        fields.pop("reason", None)
    audit_ipc.request("append", event=kind, details=fields)


def history(home, run, stamp):
    # Repeated approval denials cannot evict the admission intent. Select the
    # latest transition and last policy receipt alongside the immutable request.
    with closing(storage.connect(home, "audit", readonly=True)) as db:
        rows = db.execute(
            "WITH context AS (SELECT id,payload,json_extract(payload,'$.event') AS kind FROM events "
            "WHERE json_extract(payload,'$.details.run')=? AND json_extract(payload,'$.details.source_ns')=?) "
            "SELECT payload FROM context WHERE id IN (SELECT MAX(id) FROM context GROUP BY kind) "
            "ORDER BY id DESC",
            (run, stamp),
        ).fetchall()
    return [json.loads(r[0]) for r in rows]


def policy(home, data):
    """Allow only scalar policy fields. The policy cannot supply actor evidence."""
    msg = json.loads(data)
    if (not isinstance(msg, dict) or storage.encode(msg).encode() != data
            or set(msg) != {"op", "event", "details"} or msg["op"] != "append"):
        raise ValueError("policy packet")
    kind, fields = msg["event"], msg["details"]
    extra = {"decision": {"outcome", "resource", "value", "pid", "start_ticks"},
             "proposal_rejected": {"window_ns", "prior_ns", "reason"},
             "lease_request": set(), "lease_result": {"outcome"}, "transport_failure": set()}
    required = {"incident_id", "run"} | extra[kind]
    if kind != "proposal_rejected":
        required.add("source_ns")
    if not isinstance(fields, dict) or set(fields) != required:
        raise ValueError("policy fields")
    if not all(type(fields[name]) is str and KEY.fullmatch(fields[name]) for name in ("incident_id", "run")):
        raise ValueError("wrong context")
    if kind == "proposal_rejected":
        if (not re.fullmatch("[a-z_]{1,64}", fields["reason"])
                or not STAMP.fullmatch(str(fields["window_ns"]))
                or fields["prior_ns"] is not None and not STAMP.fullmatch(str(fields["prior_ns"]))):
            raise ValueError("invalid rejection")
        return kind, fields
    if type(fields["source_ns"]) is not int or not STAMP.fullmatch(str(fields["source_ns"])):
        raise ValueError("wrong window")
    if kind == "decision":
        with closing(storage.connect(home, "audit", readonly=True)) as db:
            duplicate = db.execute(
                "SELECT 1 FROM events WHERE json_extract(payload,'$.details.incident_id')=? LIMIT 1",
                (fields["incident_id"],),
            ).fetchone()
        if duplicate or any(row["event"] in POLICY_EVENTS
                            for row in history(home, fields["run"], fields["source_ns"])):
            raise ValueError("replayed decision")
        if (fields["outcome"] not in ("CANDIDATE", "DENY", "RECOMMEND")
                or fields["resource"] not in ("cpu", "memory", "io")
                or any(type(fields[k]) is not int or not 0 < fields[k] < 2**63
                       for k in ("value", "pid", "start_ticks"))):
            raise ValueError("bad policy decision")
    else:
        records = history(home, fields["run"], fields["source_ns"])
        prior = next((r for r in records if r["details"].get("incident_id") == fields["incident_id"]
                      and r["event"] in POLICY_EVENTS), None)
        if kind == "lease_request":
            if not prior or prior["event"] != "decision" or prior["details"]["outcome"] != "CANDIDATE":
                raise ValueError("no matching candidate")
        elif (kind == "lease_result" and prior and prior["event"] == "decision"
              and prior["details"]["outcome"] == "CANDIDATE" and fields["outcome"] == "DENY"):
            # Local health can expire before the request is sent.
            return kind, fields
        elif (not prior or prior["event"] != "lease_request"
              or fields.get("outcome") not in (None, "DENY", "LEASED")):
            raise ValueError("missing request")
        if kind == "lease_result" and fields["outcome"] == "LEASED" and not any(
                r["event"] == "action" and r["details"].get("stage") == "verified"
                and r["details"].get("incident_id") == fields["incident_id"] for r in records):
            raise ValueError("actor has not confirmed readback")
    return kind, fields


def actor(home, packet):
    """Only the authenticated actor emits this fixed, bounded ASCII grammar."""
    tag, stage, caller, run, stamp, value, case, owner, reviewer, *target = packet.decode("ascii").split(" ")
    if (tag != "action-v2" or not re.fullmatch("0|[1-9][0-9]{0,9}", caller)
            or int(caller) > 2**32 - 1):
        raise ValueError("invalid trace")
    if stage in ("peer_denied", "invalid_request") and not target and all(
            v == "-" for v in (run, stamp, value, case, owner, reviewer)):
        return "action", dict(stage=stage, caller_uid=int(caller), outcome="DENY",
                              incident_id=uuid.uuid4().hex)
    if (stage not in TRANSITIONS or not KEY.fullmatch(run) or not STAMP.fullmatch(stamp)
            or not re.fullmatch("[a-z0-9_]{1,24}", value)):
        raise ValueError("invalid action")
    rows = history(home, run, int(stamp))
    request = next((r for r in rows if r["event"] == "lease_request"), None)
    if not request or int(caller) != request["details"]["producer_uid"]:
        raise ValueError("no admitted requester")
    key = request["details"]["incident_id"]
    decision = next((r["details"] for r in rows if r["event"] == "decision"), None)
    if not decision or decision["incident_id"] != key:
        raise ValueError("missing decision")
    identity = [str(decision[k]) for k in ("pid", "start_ticks", "resource", "value")]
    if (len(target) != 5 or target[:4] != identity
            or not re.fullmatch("max|[1-9][0-9]{0,18}", target[-1])):
        raise ValueError("wrong target or value")
    prior = target[-1]
    records = [r for r in rows if r["details"].get("incident_id") == key]
    earlier = next(r for r in records if r["event"] in ("action", "lease_request"))
    if earlier["event"] == "action" and prior != earlier["details"]["prior"]:
        raise ValueError("changed baseline")
    if earlier["details"].get("stage", earlier["event"]) not in TRANSITIONS[stage]:
        raise ValueError("out of order action")
    fields = dict(run=run, source_ns=int(stamp), incident_id=key, caller_uid=int(caller),
                  stage=stage, outcome=value, resource=decision["resource"],
                  value=decision["value"], prior=prior)
    if stage == "verified":
        fields["readback"] = str(decision["value"])
    elif stage in ("restored", "reconciled"):
        fields["readback"] = prior
    if stage == "restored" and value == "expired" and earlier["details"].get("stage") != "verified":
        raise ValueError("cannot claim success before verification")
    if stage.startswith("review") or stage == "reconciled":
        if not re.fullmatch("[a-zA-Z0-9-]{4,48}", case):
            raise ValueError("bad review")
        fields.update(case=case)
        if stage == "review_denied" and (owner, reviewer) != ("-", "-"):
            raise ValueError("unverified reviewers")
        if stage != "review_denied":
            if not all(re.fullmatch("[1-9][0-9]{0,9}", u) for u in (owner, reviewer)) or owner == reviewer:
                raise ValueError("bad reviewers")
            if any(int(u) >= 2**32-1 or int(u) == int(caller) for u in (owner, reviewer)):
                raise ValueError("conflicting review roles")
            fields.update(owner_uid=int(owner), reviewer_uid=int(reviewer))
            if stage != "review" and any(fields[k] != earlier["details"][k]
                                         for k in ("case", "owner_uid", "reviewer_uid", "outcome")):
                raise ValueError("changed review")
    elif (case, owner, reviewer) != ("-", "-", "-"):
        raise ValueError("unexpected review")
    outcomes = {
        "attempt": {"begin"}, "verified": {"readback"}, "unconfirmed": {"unknown"},
        "aborted": {"no_write"}, "restored": {"expired", "fallback"},
        "restore_failed": {"pending"},
    }
    if value not in outcomes.get(stage, {"restore", "confirm"}):
        raise ValueError("invalid result")
    return "action", fields
