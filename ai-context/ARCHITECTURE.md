# Architecture

[Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [guest evidence](../documentation/gp1-final/VM_VALIDATION.md).

## Service release 23b6a4f

The live defense launcher runs separate collector, watchdog and HTTP processes. Nine Rust and 24 Python tests passed locally. Two finite Linux runs demonstrated a real blocking cycle and ordinary locking. At that earlier milestone the actuator used files and sockets. Inference remains disconnected. See the operating guide, test report and SPMP in documentation/gp1-final. Use the service launcher for the defense. Earlier observer counts describe previous builds.


The proposed flow separates collection, inference, decision/policy, guarded actuation, watchdog and read-only viewing. See [C4](../documentation/architecture/c4/README.md) and [behavior views](../documentation/architecture/uml-and-supporting-diagrams/README.md). Telemetry/decision and audit stores are separate [schemas](../documentation/data-model/README.md). The [read-only observer](../gp1_demo/README.md) combines procfs sampling, local SQLite stores, a health thread and a loopback dashboard. A Rust subprocess checks exclusive mutex wait cycles from a cooperating application. Model services and actuation are excluded.
