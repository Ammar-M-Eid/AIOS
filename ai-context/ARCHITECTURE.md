# Architecture

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.

[AI boundary](../documentation/gp1-final/AI_INTEGRATION_CONTRACT.md) · [Trace matrix](../documentation/gp1-final/SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv) · [Test ledger](../documentation/gp1-final/SOFTWARE_ENGINEERING_TEST_REPORT.md) · [Revision history](../documentation/gp1-final/SOFTWARE_ENGINEERING_CHANGELOG.md) · [Defense guide](../documentation/gp1-final/SOFTWARE_ENGINEERING_DEFENSE_GUIDE.md)



**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../research/RAM_TAIL.md)  |  [Three-page comparison](../research/ram-window/RAM-tail.pdf)  |  [Timing summary](../research/ram-window/split/summary.json)  |  [Rejected trial](../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../research/RAM_DEADLINES.md)  |  [One-page results](../research/ram-window/deadline/RAM-deadlines.pdf)  |  [Replay data](../research/ram-window/deadline/summary.json)



**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md)  |  [All job counts](../research/ram-window/reserved/summary.json)  |  [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf)  |  [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md)  |  [Default scheduler](../research/RAM_WINDOW_RESULTS.md)  |  [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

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

## Cooperating destination

The next launcher removes the foreground page-size hint and reuses R's original mapping. With --direct-peer, the back worker opts into a view of its own 96 MiB region. This cooperation holds no authority over a setting. All B/R/T workers write 0x5A across the same slots. The loop reports complete 4 MiB assignments and verifies every destination byte after the timed period. Disable enrollment by dropping the opt-in at launcher build time. Memory policy denial still blocks lease and foreground mapping reuse. The loaded rollback path proceeds independently of the local copy loop.

## Split verification handoff

The [third experiment](../research/RAM_TAIL.md) adds one enrolled helper thread to the foreground worker only in the authorized guest profile. Its executor starts on demand, hashes slot 1 of each three-part request and joins within that burst. The main thread hashes slots 0 and 2 and combines all three digests in slot order. Thread clocks are stored separately. The actor still tracks the original process and memory group. GPU and other kernel interfaces are outside this path. The helper shares the guest CPU used by the background worker. The uncapped job counter and a byte-level destination check protect the admission test against silent data loss.

## Two-lane application opt-in

Revision 00ef763 keeps both foreground mappings in the enrolled memory group. The primary subject stays on guest CPU 0. A single enrolled helper shares CPU 1 with the unrestricted peer. Startup and shutdown count against response time. The middle digest must join before the next arrival can be processed. The worker sends no policy commands. For evidence use [the individual job clocks](../research/RAM_TAIL.md) and [the replay](../tools/vmware/tail.py). The default profile starts without the helper.

## Startup ownership

The [enrolled worker](../tools/vmware/study.py) uses the existing single foreground cgroup with a timing-only command channel. The independent policy service still checks enrollment, freshness and bounds and the Rust actuator alone changes memory.high. The worker receives its scoped reuse profile after readback. Its single helper hashes one part of the current request on guest CPU 1. The primary handles the other two and checks the ordered digest before completing the response. The permit monitor can restore the enrolled leaf while both workers run. The extra view belongs to the policy UID and grants no cgroup ownership. See UC-07, UC-08, UC-10, UC-12, UC-13 and UC-15 in the [catalog](../documentation/requirements/AIOS_Use_Case_Catalog.csv).

The tiled study uses one 512 KiB buffer per lane and one incremental digest per 4 MiB slot. The single helper shares the foreground identity and memory budget. It operates on a read descriptor in the same guest. The previous executor runs in the same comparison with 4 MiB per lane. Enrollment, readback, deadline and watchdog rules apply to both.
