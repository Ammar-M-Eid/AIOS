# Linux software engineering release

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md)  |  [All job counts](../research/ram-window/reserved/summary.json)  |  [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf)  |  [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md)  |  [Default scheduler](../research/RAM_WINDOW_RESULTS.md)  |  [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

[Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [test conditions](../documentation/gp1-final/VM_VALIDATION.md).

Start with the [multi-process service and live defense guide](../documentation/gp1-final/OPERATIONS.md). The commands below describe the smaller standalone observer. The optional [lab actuator](../actuator/README.md) is separate and disconnected by default.

This GP1 build runs without a model. Python reads procfs, stores samples and serves a local dashboard. Rust checks the enrolled application's mutex wait graph. The observer has no actuator, policy writer or model endpoint.

## Installed and personal dashboards

The installed [observation profile](../deploy/README.md) serves a short-lived read model through its own locked account. Use the separate tmpfiles directory and all three systemd units together. A personal invocation of `gp1_demo.service run` still starts its own server under the invoking UID. Only the installed profile has the tested three-identity boundary.

## Reproduce on Linux

Use Python 3.10 or newer, a current stable Rust compiler and Cargo with a Linux linker. Use an ordinary account on an approved, single-user Linux guest. Run from the repository root.

    cargo test --locked --offline
    cargo build --release --locked --offline
    install -m 755 target/release/deadlock gp1_demo/deadlock
    python3 -B -m unittest discover -s tests -v

The binary is local and ignored by Git. On a machine with the x86_64 Linux musl standard library and rust-lld, the equivalent standalone build is

    rustc --edition 2021 --target x86_64-unknown-linux-musl -C linker=rust-lld -O gp1_demo/deadlock.rs -o gp1_demo/deadlock

Run the following in a Linux shell. The private directory must be on a Linux filesystem. The fixture starts two daemon threads in its own short-lived process. It exits after 20 seconds even if both threads are waiting. The observer stays up long enough to show expired evidence.

    demo=$(mktemp -d)
    python3 -B -m gp1_demo.locks "$demo/waits.json" --cycle --seconds 20 &
    python3 -B -m gp1_demo.observe --home "$demo/state" --snapshot "$demo/waits.json" --enrollment example --count 35

Open http://127.0.0.1:8765 while the observer is running. Select Mutex evidence to trace the two edges. The first sample may precede publication. Within five seconds of the last snapshot plus polling delay the current verdict becomes unknown. Repeat with a fresh directory and omit --cycle for ordinary lock use. Omit both --snapshot and --enrollment for host monitoring alone. Add --pid only for approved processes. The default process is the observer. Each run requires a new state directory.

## Resource checks

| Observation | Source and unit | Where to inspect |
|---|---|---|
| Host and per-core CPU | /proc/stat counter deltas, percent excluding idle and I/O wait | CPU chart and Pressure & quality |
| Memory and swap | /proc/meminfo converted to bytes, used fraction from available memory | Memory chart and Pressure & quality |
| Faults and reclaim | /proc/vmstat cumulative faults and scanned or reclaimed pages, rates per second when available | Pressure & quality |
| Disk I/O | /proc/diskstats sectors converted to bytes and bytes/s by major and minor device number | Pressure & quality |
| CPU, memory and I/O stalls | /proc/pressure, some and supported full averages over 10, 60 and 300 seconds in percent, cumulative microseconds | Pressure & quality |
| Process | PID and start ticks, state, one-core CPU percent, RSS bytes, optional read and write bytes and rates | Processes and local status API |
| Mutex waits | Explicit waiter, exclusive lock and owner tokens from one application | Mutex evidence |

Rates need two readings. Missing access, unsupported channels and reset counters must be distinguished from measured zero. Host CPU full is undefined. Device rows can include partitions and their parents. Do not sum them. PID and start ticks distinguish process lifetimes. UTC and monotonic time, run and boot identity accompany each private frame.

## Deadlock evidence

The cooperative registry takes a consistent snapshot under its own condition lock. Only instrumented, exclusive, blocking, non-recursive mutexes participate. The adapter checks version, enrollment, boot, completeness, age and token format before invoking the Rust executable over standard input. Rust rejects multiple waits per thread and contradictory lock owners. It follows each waiter to its owner and emits only the repeated portion of a path. Ordered maps make traversal deterministic with O(n log n) time and O(n) space.

An observed cycle identifies circular wait within this contract. No observed cycle applies only to that snapshot. Unknown includes missing, invalid, inconsistent or stale evidence and detector failure. Disabled means no enrollment. The enrollment string is a scope check, not authentication. A trusted publisher and private directory are required. Uninstrumented applications, kernel locks, timed waits and distributed deadlocks are outside coverage. Pressure, blocked tasks and lack of progress alone never establish a cycle. There is no automatic recovery or process termination.

## Storage and operational limits

The observer permits 1 to 600 samples and up to 64 requested PIDs. SQLite retains up to 600 frames with a 128 MiB page limit. A separate audit database records lifecycle and diagnostic transitions. A monitoring thread checks freshness and chain consistency. It shares the observer process and cannot survive its failure. The local chain has no external anchor. Replacing the whole database is outside its protection. The HTTP service binds to IPv4 loopback and exposes GET views only. Other local users may reach loopback. Keep both databases and snapshots private and remove them according to the agreed retention policy.

## Verification record

On Ubuntu 26.04.1 WSL2, Rust 1.100.1 passed three graph tests. The Python suite ran as an unprivileged account. The live fixture produced an observed two-thread cycle in three frames. The suite checked resource fields, the dashboard and four API routes, rejected POST, simulated expiry and detected an edited audit payload. These are functional tests. Workload impact, overhead budgets and permanent service deployment remain open. No stress workload, kernel write or AI execution is required.

The original four-sample fallback remains available through python3 -B -m gp1_demo --samples 4 --interval 0.5. Its saved JSON predates the Rust integration and contains no lock evidence.

## Review checks for the read-only release

Run `python3 -B -m gp1_demo.service doctor` before demonstrating the target. The defense launcher checks real PSI parsing for CPU, memory and I/O, the detector and the invoking account. The loopback listener must be able to bind the selected port. Collection without the defense launcher can continue on degraded systems. A missing channel is recorded separately from a numeric zero.

View /api/status and compare sample_fresh with collector. Stopped and failed sessions suppress diagnostic conclusions and cannot obtain a new permit. A fresh frame alone cannot enable a lease. The LEAVE reason and input_reason distinguish malformed JSON, unreadable or missing input, no prior window, an old timestamp, a different run or window, changed process identity, unknown resource and bounds failure. Each rejected window appends a proposal_rejected event without the payload or path.

Run `python3 -B -m unittest tools.test_defense_review` on Linux. For browser recovery, install the optional Playwright package in a separate development environment and run `python3 -B tools/check_dashboard_recovery.py --browser /path/to/chrome`. It uses isolated HTTP fixtures, including the unhealthy and disconnected cases. See the [audit response](../documentation/gp1-final/REVIEW_RESPONSE.md).


## Current developer references

Read the [versioned projection](../documentation/gp1-final/AI_INTEGRATION_CONTRACT.md) for features and reply binding. [Recovery](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) covers the latched watchdog, bounded SQLite files and paired-store restore. Run `python3 -B -m tools.measure_observer` for the short observation-only fixture. Use a private directory for state.
