"""Decide from two completed application windows. This module cannot write controls."""

from math import isfinite


def eligible(resource, history, *, near_budget=False):
    """Treat missing, inconsistent or reset evidence as ineligible."""
    if (
        resource not in ("cpu", "memory", "io")
        or type(history) is not list
        or len(history) != 2
    ):
        return False
    for w in history:
        if type(w) is not dict or type(w.get("n")) is not int or w["n"] != 8:
            return False
        misses = w.get("active_misses")
        raw = w.get("missed")
        pressure = w.get("psi")
        if (
            type(raw) is not int
            or type(misses) is not int
            or not 0 <= misses <= raw <= 8
            or type(pressure) not in (int, float)
            or not 0 <= pressure <= 100
            or not isfinite(pressure)
        ):
            return False
        if resource == "memory":
            events = w.get("high_delta")
            if type(events) is not int or events < 1 or pressure < 0.1:
                return False
        elif pressure < 1 or misses < 2:
            return False
    total = sum(w["active_misses"] for w in history)
    if near_budget and resource == "memory" and total == 1:
        # Only the opt-in guest profile has a fixed 25 ms service budget.
        # In an eight-response history p95 is the maximum response time.
        for w in history:
            tail = w.get("p95")
            if (type(tail) not in (int, float) or not 20 <= tail <= 10_000
                    or (tail > 25.001 and not w["missed"])
                    or (tail < 25 and w["missed"])):
                return False
        return True
    return total >= 2
