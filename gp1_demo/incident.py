"""One observation safety incident across detection, denial, fallback and recovery."""
import json
import re
import uuid
from contextlib import closing

from . import storage

STEPS = ("detected", "denied", "fallback", "recovered")
CAUSES = ("watchdog_missing", "collector_missing", "stale", "audit_failure", "unavailable",
          "observed_cycle")


def validate_record(fields):
    if (not re.fullmatch("[0-9a-f]{32}", fields["incident_id"])
            or fields["stage"] not in STEPS or fields["reason"] not in CAUSES
            or not re.fullmatch("[1-9][0-9]{0,18}", fields["source_ns"])):
        raise ValueError("invalid incident")


def check_transition(home, fields):
    """A caller may not change the run, cause or evidence, or skip recovery gates."""
    with closing(storage.connect(home, "audit", readonly=True)) as db:
        rows = db.execute(
            "SELECT payload FROM events WHERE json_extract(payload,'$.details.incident_id')=? "
            "ORDER BY id LIMIT 5", (fields["incident_id"],)
        ).fetchall()
    if len(rows) >= len(STEPS) or fields["stage"] != STEPS[len(rows)]:
        raise ValueError("unexpected incident stage")
    for row, stage in zip(rows, STEPS):
        earlier = json.loads(row[0])["details"]
        if earlier["stage"] != stage or any(earlier[k] != fields[k] for k in ("run", "reason", "mode")):
            raise ValueError("cross-incident transition")
        if fields["stage"] != "recovered" and earlier["source_ns"] != fields["source_ns"]:
            raise ValueError("changed incident source")
        if int(fields["source_ns"]) < int(earlier["source_ns"]):
            raise ValueError("earlier evidence")


class Episode:
    def __init__(self, run):
        self.run = run
        self.active = None
        self.armed = False

    def update(self, home, sample, health):
        if sample["run"] != self.run or sample["mode"] != "OBSERVE_ONLY":
            raise ValueError("wrong observer scope")
        cause = sample["diagnostic"]["state"]
        trigger = health
        if health == "ready":
            trigger = cause if cause == "observed_cycle" else None
        if trigger is None:
            self.armed = True
        if self.active is None:
            if trigger not in CAUSES or (not self.armed and trigger == "watchdog_missing"):
                return
            self.active = dict(incident_id=uuid.uuid4().hex, run=self.run, reason=trigger,
                               mode="OBSERVE_ONLY", source_ns=str(sample["mono_ns"]))
            for step in STEPS[:3]:
                self.record(home, step)
        if not trigger and (self.active["reason"] != "observed_cycle" or cause == "no_observed_cycle"):
            self.active["source_ns"] = str(sample["mono_ns"])
            self.record(home, "recovered")
            sample["incident"] = self.active
            self.active = None
        else:
            sample["incident"] = self.active.copy()

    def record(self, home, step):
        metadata = {k: v for k, v in self.active.items() if k not in ("stage", "audit_seq")}
        seq = storage.audit(home, "incident", stage=step, **metadata)
        self.active.update(stage=step, audit_seq=seq)
