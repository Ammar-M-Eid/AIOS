# Local architecture index

From the repository root in an isolated Python environment, run

    python -m pip install graphifyy==0.9.133
    python tools/local_graph.py --refresh
    python tools/local_graph.py --check

The [Graphify project](https://github.com/Graphify-Labs/graphify) supplies Python and Rust parsers. The script indexes tracked Python and Rust files recursively, including tools/vmware. A separate path index covers tracked documents, prompts, configuration, scripts and evidence tables. Its links are literal Markdown references. No semantic model, remote indexing, generated exports, telemetry, credentials or notebook output are required. Keep the generated file local.

Example review question: how does an application snapshot reach the detector? The graph shows diagnose calling load_json and evaluate. Source inspection confirms evaluate invokes the Rust binary over stdin. Graphify identifies detect and its Rust tests separately. A cross-language call, shared database, URL route or timing guarantee must be checked against code and integration tests. Unresolved references, including external imports, carry file_type unresolved so every edge has two endpoints. Counts describe this index only.

Run from the Git root after staging new public files. The freshness check uses tracked working file paths and LF-normalized contents of indexed types. It needs only Python. A fresh clone requires a rebuild. Review the diff and refresh before handoff.

## Review routes

Use parse_proposal, read_proposal and decide for rejection reasons. Trace watch_once, set_collector, status and the Rust lease_duration check separately. The paired scoreboard calls evaluate and compare. Protocol, pilot correction, requirements scope and defense records use literal Markdown links. The JSON graph stays local. A command-line usage or dashboard behavior needs direct verification outside Graphify.

## Deadline review route

[Guest worker](../tools/vmware/study.py) calls the pressure rule before requesting a lease. [Replay](../tools/vmware/deadlines.py) reads the three transcripts, calls the matched validator, and computes the per-block floor in compare. Follow [the study](../research/RAM_DEADLINES.md) to the recorded counts and [regression checks](../tools/vmware/test_deadlines.py).

## Regression investigation

Trace [policy history](../gp1_demo/pressure_gate.py) to [request samples](../tools/vmware/study.py), [accuracy checks](../tools/vmware/matched.py), [counting](../tools/vmware/tail.py) and [corruption tests](../tools/vmware/test_tail.py). The controller can propose a bounded lease. The kernel, Rust actor and observer journal supply separate evidence. [The comparison](../research/RAM_TAIL.md) links every fresh guest. Verify dynamic results through the CLI.

## First arrival and shutdown

Follow [the enrolled reader and DigestLane](../tools/vmware/study.py) through [request-clock validation](../tools/vmware/matched.py) to [per-pair scoring](../tools/vmware/tail.py), [Linux proof and mutation tests](../tools/vmware/test_startup.py) and [two-page evidence generation](../tools/vmware/startup_report.py). Check [the study](../research/RAM_STARTUP.md) for the clock amendment and the rejected cohort. Graph edges establish code references. Replay determines the scores.
