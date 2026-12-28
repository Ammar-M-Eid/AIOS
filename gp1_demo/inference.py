"""Observation-only v1 forecast exchange. No policy or actuator dependencies."""

import time

from .diagnostics import TOKEN, TTL, load_json

RESOURCES = ("cpu", "memory", "io")
HORIZON = 1_000_000_000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def counter(value):
    return type(value) is int and value >= 0


def metric(value, upper=None):
    bound = upper if upper is not None else 2**64 - 1
    require(type(value) in (float, int) and 0 <= value <= bound, "invalid feature")
    return value


def request(sample, resource, pid, start_ticks, boot, now):
    """Project one local features.json frame to a typed, process-scoped request."""
    require(type(sample["version"]) is int and sample["version"] == 1, "schema")
    require(resource in RESOURCES and TOKEN.fullmatch(sample["run"]), "source")
    require(type(boot) is str and boot and sample["boot"] == boot and counter(now)
            and counter(sample["mono_ns"]) and 0 <= now - sample["mono_ns"] < HORIZON,
            "stale")
    require(counter(pid) and pid and counter(start_ticks), "identity")
    matches = [p for p in sample["processes"] if p["pid"] == pid]
    require(len(matches) == 1, "missing or duplicate process")
    process = matches[0]
    require(counter(process["pid"]) and counter(process["start_ticks"])
            and process["start_ticks"] == start_ticks, "identity")

    require(process["state"] not in ("Z", "X"), "inactive target")
    host = sample["host"]
    interval = host["interval_ns"]
    require(counter(interval) and 0 < interval <= min(TTL, sample["mono_ns"]), "interval")
    quality = sample["quality"]
    require(type(quality) is dict and type(process["quality"]) is dict
            and not {"cpu", "interval", "psi." + resource, str(pid)}.intersection(quality)
            and "cpu" not in process["quality"], "source quality")
    values = {
        "host_cpu_pct": metric(host["cpu_pct"]["cpu"], 100),
        "process_cpu_pct": metric(process["cpu_pct"]),
        "psi_some_avg10_pct": metric(host["psi"][resource]["some"]["avg10_pct"], 100),
    }
    if resource == "memory":
        require(not {"memory", "memory.MemTotal", "memory.MemAvailable"}.intersection(quality),
                "memory")
        memory = host["memory_bytes"]
        total, available = memory["MemTotal"], memory["MemAvailable"]
        rss = process["rss_bytes"]
        require(counter(total) and counter(available) and counter(rss)
                and 0 <= available <= total and total > 0, "memory")
        values.update(total_bytes=total, available_bytes=available, rss_bytes=rss)
    if resource == "io":
        require(not {"io", "io_rates"}.intersection(process["quality"]), "io")
        rates = process["io_rates"]
        values.update(read_bytes_s=metric(rates["read_bytes_s"]),
                      write_bytes_s=metric(rates["write_bytes_s"]))
    return dict(
        schema="aios.forecast.v1", resource=resource, boot=boot,
        run=sample["run"], pid=pid, start_ticks=start_ticks,
        feature_cutoff_ns=sample["mono_ns"], interval_ns=interval,
        horizon_ns=HORIZON, features=values,
    )


def validate(reply, expected, now, model_version):
    """Bind a reply to the caller's own unmodified request and local receipt clock."""
    context = expected.keys() - {"features"}
    fields = {"prediction_ns", "model_version", "label", "confidence"}
    require(type(reply) is dict and reply.keys() == context | fields, "schema")
    for key in context:
        require(type(reply[key]) is type(expected[key]) and reply[key] == expected[key],
                "window mismatch")
    require(TOKEN.fullmatch(model_version) and reply["model_version"] == model_version,
            "model mismatch")
    cutoff = expected["feature_cutoff_ns"]
    timestamp = reply["prediction_ns"]
    require(counter(now) and counter(timestamp)
            and cutoff <= timestamp <= now < cutoff + expected["horizon_ns"], "expired")
    if reply["label"] == "abstain":
        require(reply["confidence"] is None, "abstention")
        return None
    require(reply["label"] in ("pressure", "clear"), "label")
    metric(reply["confidence"], 1)
    return reply


def observe(sample, resource, pid, start_ticks, boot, path, model_version):
    """Read one local reply without waiting for a producer or issuing commands."""
    if path is None:
        return None, "disconnected"
    try:
        expected = request(sample, resource, pid, start_ticks, boot, time.monotonic_ns())
        reply = load_json(path, limit=4096)
        prediction = validate(reply, expected, time.monotonic_ns(), model_version)
        return prediction, "observed" if prediction else "abstained"
    except TimeoutError:
        return None, "timeout"
    except OSError:
        return None, "unavailable"
    except (ValueError, KeyError, TypeError, RecursionError, OverflowError, AttributeError):
        return None, "rejected"
