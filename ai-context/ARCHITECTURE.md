# Architecture

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../research/RAM_DEADLINES.md) · [One-page results](../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../research/ram-window/deadline/summary.json)



**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../research/MATCHED_RESULTS.md) and [reproducible evidence](../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [guest evidence](../documentation/gp1-final/VM_VALIDATION.md).

## Service release 23b6a4f

The live defense launcher runs separate collector, watchdog and HTTP processes. Nine Rust and 24 Python tests passed locally. Two finite Linux runs demonstrated a real blocking cycle and ordinary locking. At that earlier milestone the actuator used files and sockets. Inference remains disconnected. See the operating guide, test report and SPMP in documentation/gp1-final. Use the service launcher for the defense. Earlier observer counts describe previous builds.


The proposed flow separates collection, inference, decision/policy, guarded actuation, watchdog and read-only viewing. See [C4](../documentation/architecture/c4/README.md) and [behavior views](../documentation/architecture/uml-and-supporting-diagrams/README.md). Telemetry/decision and audit stores are separate [schemas](../documentation/data-model/README.md). The [read-only observer](../gp1_demo/README.md) combines procfs sampling, local SQLite stores, a health thread and a loopback dashboard. A Rust subprocess checks exclusive mutex wait cycles from a cooperating application. Model services and actuation are excluded.

## Matched decision path

The guest workload sends two foreground windows to [eligible](../gp1_demo/pressure_gate.py). Resource evidence and active deadline misses supply a Boolean. The lab selects the legacy, observe, fixed or revised arm and separately submits any lease through the collector socket path. Only the privileged fixture sets the fixed benchmark directly. A monitor can revoke the permit. The actuator checks the journal, reads back the setting and restores the prior value. Transcript validation recomputes eligibility and order offline. [Case definitions](../research/matched/README.md)

## RAM evaluation window

The [isolated guest builder](../tools/vmware/build_helper.py) adds the window marker. The [guest harness](../tools/vmware/study.py) launches identical observers, permit monitors and actors in both arms. Two windows feed eligible. A positive D history submits a proposal through the collector socket path. The [Rust profile](../actuator/src/main.rs) checks enrollment and exact control values before writing. A polling thread times permit withdrawal, readback and journal clearance during the F fault. [Protocol](../research/RAM_WINDOW_PLAN.md).

## Enrolled workspace

Only the enrolled guest worker cooperated. After the Rust actuator verified a 64 to 160 MiB memory.high lease, the foreground reused a 4 MiB mapping across the scheduled burst. Ordinary service stays in observation mode. The lab passes a burst-local reuse bit after the lease readback. The foreground retains one scratch mapping through that burst, including a watchdog fault. Reuse conveys no actor capability. The actor can independently restore the original threshold while the foreground runs.

## Tail admission boundary

The [pressure rule](../gp1_demo/pressure_gate.py) receives two eight-response summaries. Only the guest controller T opts into near_budget. UC-02 supplies measurements. UC-07 gates policy, UC-08 requires actor revalidation, UC-10 governs the RAM write and UC-15 scores overhead and workload impact. See the [use-case catalog](../documentation/requirements/AIOS_Use_Case_Catalog.csv). Admission still sends a proposal via the collector and private actor socket. Only Rust controls the six-second 160 MiB threshold. The front process creates one private 4 MiB workspace and requests huge pages on verified T application. A hint cannot guarantee the kernel chose large pages. Revocation restores the owned leaf asynchronously. The process closes its own mapping with the last job. The ordinary service remains read-only.
