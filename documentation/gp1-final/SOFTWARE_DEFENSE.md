# Software engineering defense

## Current coverage at closeout

For current code use the [build report](SOFTWARE_ENGINEERING_TEST_REPORT.md), [requirements verification](SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv) and [operator procedure](SOFTWARE_ENGINEERING_RUNBOOK.md). The [paced cohort](RAM_STARTUP_FINAL_RESULTS.md) missed 12 of 810 deadlines. The split series retains 25 of 810 as its historical result. The earlier sections below remain tied to their respective revisions.


**Ubuntu 26.10 RAM startup still missed 26 of 810 deadlines.** The smaller buffers cut median first response from 43.64 to 15.40 ms across the archived and fresh series. Seven of nine first requests met 25 ms. Early misses rose from 22 to 26. The two opening bursts on boots 2 and 3 accounted for 20 losses. All 540 later requests met their deadlines.

The candidate retained at least 88.46% of the previous worker's copies and 122.69% of observation in every pair. The median block p95 was 12.58 ms. The previous worker recorded 21 early and 81 total misses on the same three boots. The candidate failed both historical deadline targets and the paired early target. Keep the previous worker as the reference. The rejected general queue missed 75 deadlines on three separate boots.

[Boot-by-boot study](../../research/RAM_STARTUP.md) | [Results PDF](../../research/ram-window/RAM-startup.pdf) | [Recomputed counts](../../research/ram-window/tiles/summary.json)

**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../../research/RAM_TAIL.md) · [Three-page comparison](../../research/ram-window/RAM-tail.pdf) · [Timing summary](../../research/ram-window/split/summary.json) · [Rejected trial](../../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../../research/RAM_DEADLINES.md) · [One-page results](../../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../../research/ram-window/deadline/summary.json)


**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../../research/RAM_RESERVED_RESULTS.md) · [All job counts](../../research/ram-window/reserved/summary.json) · [Two-page review](../../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../../research/RAM_PEER_RESULTS.md) · [Default scheduler](../../research/RAM_WINDOW_RESULTS.md) · [Audit response](../../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../../research/MATCHED_RESULTS.md) and [reproducible evidence](../../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](../../research/WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

Open [the VM test record](VM_VALIDATION.md) alongside [the readings](VM_RESULTS.json). Trace one fault from audit mutation through permit removal to restoration. Explain why memory.high returns to max and why the I/O trial needs an explicit scratch-device weight.

**What we can demonstrate.** On a single Linux guest we observe resource use, identify circular waits in an enrolled application and explain when the evidence expires. The system leaves scheduling and recovery to Linux and the application owner. Inference is disconnected.

## The running architecture

```mermaid
flowchart LR
  P["Linux procfs"] -->|counters and PSI| O["Python observer"]
  M["Cooperative application"] -->|atomic lock snapshot| V["Evidence validator"]
  V -->|validated wait edges on stdin| R["Rust cycle detector"]
  R -->|cycle paths on stdout| V
  V -->|verdict and evidence| O
  O -->|bounded samples| S[(SQLite frames)]
  O -->|state transitions| A[(SQLite audit)]
  S -->|sample age| H["Watchdog process"]
  A -->|chain check| H
  H -->|heartbeat| S
  H -->|health changes| A
  S -->|queries| W["Loopback HTTP"]
  A -->|queries| W
  W -->|GET responses| B["Browser"]
```

In the service release, the collector and validator share a process. The health monitor and HTTP server are independent child processes. The Rust executable runs once per valid snapshot. The [C4 design](../architecture/c4/README.md) also shows future services. This diagram is the deployed subset. The dashboard is a query interface. There is no path to a kernel writer.

## Decisions and alternatives

| Question | Choice and reason | Cost and reconsideration trigger |
|---|---|---|
| Why procfs and PSI? | Counter deltas describe utilization. [PSI](https://docs.kernel.org/accounting/psi.html) describes waiting. Both are readable without adding a probe on the test guest. | Polling can miss brief events. Consider an approved tracing probe if event-level evidence becomes essential. |
| Why reject a plausible CPU number? | Linux documents that [iowait can fall](https://docs.kernel.org/filesystems/proc.html). Rising idle ticks can hide this. Reject the entire affected interval and resume on a valid pair. | One interval is unavailable. Show the quality flag instead of reporting zero. |
| Why cooperative instrumentation? | Exclusive, single-owner mutexes supply actual wait edges. Under the [single-instance graph assumptions](https://www.cs.uic.edu/~jbell/CourseNotes/OperatingSystems/7_Deadlocks.html), a closed wait chain establishes circular wait. | Timed waits, multiple instances, outside owners and uninstrumented locks need different evidence. |
| Why Rust behind a process boundary? | A small dependency-free binary validates ownership and finds cycles iteratively. The adapter handles freshness, bounded input and a one-second timeout. A failed child yields unknown. | Process startup adds cost. Compare against an in-process library before claiming any speed advantage. |
| Why SQLite? | One host and finite runs need no remote service. Readers use [read-only URI mode](https://www.sqlite.org/uri.html) and query-only connections. Separate stores distinguish samples from events. | No atomic transaction across stores. A local hash chain cannot detect an attacker replacing the entire database and head. |
| Why a watchdog process? | A separate interpreter checks sample freshness and audit continuity. The supervisor stops collection if a companion exits. | The host remains a common point of failure. Journal recovery after abrupt interruption needs operator review. |
| Why isolate controls from the demo? | [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) distinguishes relative CPU share, memory reclaim throttling and device limits. Each requires its own authorization, bounds and recovery. | Six guest trials verified rollback during expiry and audit failure. Crash recovery and workload benefit remain open. |

## Service evidence

[Live dashboard capture](LIVE.png) · [Two-session test report](TEST_REPORT.pdf) · [SPMP](SPMP.pdf) · [Runbook](OPERATIONS.pdf)

Run the service launcher with the cycle enabled. During the recorded 45-frame session, 41 frames showed the same wait cycle. The 20-frame comparison showed no cycle on any frame. Both sessions ended with expired evidence. A separate Rust lab actuator has six file and socket tests. It is disconnected from this demonstration.

## Six-minute engineering segment

| Time | Demonstration and speaking cue |
|---|---|
| 0–1 min | Show the diagram. Ask whether high utilization alone proves a task cannot progress. Explain utilization, pressure and lock ownership separately. |
| 1–2 min | Open the [service runbook](OPERATIONS.md). Start the finite example. Show process CPU, RSS, I/O and the quality view. Explain warmup and the single-core percentage convention. |
| 2–3 min | Use the saved sequence below if the live verdict has expired. Trace both owners. Explain why a single waiting thread is insufficient. |
| 3–4 min | Show unknown after expiry, the read-only routes and the audit mutation test. Explain why a stale cycle cannot be carried forward. |
| 4–5 min | Present the ten-sample measurement with its exclusions and the nine Rust and 24 Linux Python checks. |
| 5–6 min | Identify the shared-host failure mode, privacy boundary and remaining target-guest work. Hand off to the next confirmed speaker. |

**Offline explanation.** In the earlier 30-sample trial, sample 1 showed no cycle, samples 2–24 showed a cycle and samples 25–30 were unknown. In the fixture, thread A holds lock X and waits for Y. Thread B holds Y and waits for X. The publisher stops before the observer. A snapshot can stay valid for five seconds. Unknown means evidence expired, so recovery cannot be inferred. The sequence is a summary from the [run record](READINESS.md), with illustrative thread names.

**One cost observation.** Run `python3 -B -m gp1_demo.measure` as an ordinary Linux user. The [saved WSL measurement](MEASUREMENT.json) recorded 10 samples in 9.718 s, mean CPU of 1.303% of one core, 27,896 KiB peak RSS and 49,152 bytes of SQLite files. The first sample is immediate. CPU is child user plus system seconds divided by elapsed time. The browser, lock publisher, Rust analysis and AI were absent. The [candidate budget](../telemetry-and-operations/AIOS_Resource_Budget.csv) still needs repeated paired runs, foreground p95 and full-system measurements.

## Review gates

Use [engineering coverage](ENGINEERING.csv) for all 52 baseline requirements and the proposed mutex extension. Use [rubric evidence](RUBRIC_TRACEABILITY.csv) for the final discussion. The engineering segment cannot establish individual contribution, supervisor acceptance or a completion percentage. Confirm roles, record actual decisions and rehearsal time, and reconcile the four private university files before submission.

## RAM defense

The six scored boots passed 18 ordinary control expiries and 18 sleeping watchdog faults. We observed 17 normal full-burst RAM leases and six loaded audit failures. The loaded faults restored in 888.34 to 997.99 ms after application. The polling gap from permit loss to restoration was 25.38 to 76.68 ms. The 25 ms target was missed 376 times out of 810 under D and 792 out of 810 with observation. A lower tail cannot prove a deadline guarantee. See [guest results](../../research/RAM_PEER_RESULTS.md) and [default placement](../../research/RAM_WINDOW_RESULTS.md).

## The release argument

The worst retained peer ratio improved in successive experiments, from 65.30 through 77.97 to 81.34 percent. Only the reserved processor series qualified. Six baseline VM starts provide two failures and three newly reserved guest boots supply the placement-specific qualification. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed. Useful work is an uncapped count over 4.5 seconds. The foreground still missed 235 deadlines. Do not enable automatic controls on an arbitrary host.

## How to explain the 235 baseline

The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. R applied in 8/9 blocks and D applied in 5/9. Every abstention counts. Boot 2 block 3 accounted for 61 misses after the pressure gate declined R. In block 1 of that guest, R received a lease and still missed 47. The 25 ms target starts at each scheduled arrival. Admission time precedes the burst. Only the enrolled guest worker cooperated. After the Rust actuator verified a 64 to 160 MiB memory.high lease, the foreground reused a 4 MiB mapping across the scheduled burst. Ordinary service stays in observation mode. Show the admitted regression in 2.1 and abstention in 2.3 before explaining the median. Compare actual copies in the weakest matched pair using integer arithmetic.

## Interpreting the peer intervention

The first candidate missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. The next candidate missed 174/810 with all peer floors intact. The two failed series have separate scores. Peer copies in the weakest B comparison were 8,166 versus 6,375 in 2.2. The weakest R comparison had 8,166 versus 6,579 in 2.2. T admitted 9/9 windows. All nine T histories also qualified under the prior gate. The worst block was 3.1 with 6 misses. The median of nine full-burst p95 values was 15.033 ms for T and 23.789 ms for R. Show the exact source rows, the 25 ms threshold and the actor readbacks. Explain that the direct peer requires a participating workload. Include the worst block even if a median looks good.
