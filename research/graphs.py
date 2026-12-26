"""Check the public snapshot interface against independent SCC enumeration."""
import itertools
import json
import platform
import random
import statistics
import time

import networkx as nx

from gp1_demo.diagnostics import evaluate


def oracle(edges):
    graph = nx.DiGraph()
    graph.add_nodes_from(range(len(edges)))
    graph.add_edges_from((i, j) for i, j in enumerate(edges) if j >= 0)
    return sorted(sorted(c) for c in nx.strongly_connected_components(graph)
                  if len(c) > 1 or graph.has_edge(next(iter(c)), next(iter(c))))


def check(edges):
    # Each owner owns a single named mutex, possibly with many waiters.
    waits = [[str(i), f"m{j}", str(j)] for i, j in enumerate(edges) if j >= 0]
    snapshot = dict(version=1, boot="b", enrollment="e", run="r", mono_ns=1,
                    complete=True, kind="exclusive-blocking", waits=waits)
    expected = oracle(edges)
    start = time.perf_counter_ns()
    result = evaluate(snapshot, 1, "b", "e")
    elapsed = (time.perf_counter_ns() - start) / 1e6
    actual = sorted(sorted(int(row["waiter"]) for row in cycle) for cycle in result["cycles"])
    if actual != expected or bool(expected) != (result["state"] == "observed_cycle"):
        raise RuntimeError("component mismatch")
    return bool(expected), elapsed


def main():
    rng = random.Random(493)
    cases = list(itertools.product(range(-1, 4), repeat=4))
    cases += [tuple(rng.randrange(-1, n) for _ in range(n))
              for n in (16, 128, 1024) for _ in range(50)]
    positive = 0
    for edges in cases:
        positive += check(edges)[0]
    timings = {}
    for n in (2, 128, 1024):
        ring = list(range(1, n)) + [0]
        check(ring)
        samples = sorted(check(ring)[1] for _ in range(101))
        timings[n] = dict(median_ms=round(statistics.median(samples), 3),
                          p95_ms=round(samples[95], 3))
    print(json.dumps(dict(networkx=nx.__version__, python=platform.python_version(),
                          kernel=platform.release(), matched=len(cases),
                          cyclic=positive, acyclic=len(cases)-positive,
                          ring_timings=timings), indent=2))


if __name__ == "__main__":
    main()
