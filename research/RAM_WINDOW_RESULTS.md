# Can a temporary RAM change last through all 90 responses?

The [subsequent guest reservation](RAM_RESERVED_RESULTS.md) used separate boots and the original scoring rule. The following results stay in their initial scheduling condition.

**Full-window p95 fell in nine of nine paired windows. Median paired p95 dropped 94.04%. Background work fell below 80% in one pair, so this profile failed the release test.**

Boot 2 block 1 retained 4,443 of 6,804 copies, or 65.30%. The other eight pairs met the peer floor. The foreground missed 805 of 810 deadlines under observation and 479 of 810 with the new profile. This improvement still left more than half the requests over 25 ms.

The pressure history admitted eight actions. We retained the abstention in boot 3 block 3. Its two histories had zero and one active misses. Both runs in that block used 64 MiB. The 32.45% p95 reduction there shows how much the host can vary on its own. [Separate guest CPU placement](RAM_PEER_RESULTS.md) tests the same profile under a second enrollment condition.

[Two-page results](ram-window/RAM-window.pdf) · [Frozen design and pilot correction](RAM_WINDOW_PLAN.md) · [All pairs](ram-window/summary.json) · [Replay](ram-window/README.md) · [Previous study](MATCHED_RESULTS.md)

## How one block failed

The competitor had 4.5 seconds on both sides of boot 2 block 1. A reduction in foreground p95 from 2,043.321 to 436.580 ms coincided with a loss of 2,361 competing copies. Its foreground CPU use rose from 34.90% to 46.36% of one virtual core. The experiment does not distinguish host scheduling from memory bandwidth competition. Record the pair even though the median and total worker counts look favorable.

## Why change the actuator?

The [previous 12 MiB experiment](RECLAIM_CHECK.md) caught all three positive histories. A two-second change to 128 MiB lowered early latency but raised the p95 across all 90 arrivals. That setting left little headroom for a 32 MiB resident foreground allocation, a rotating 96 MiB file cache and the additional read buffers. The previous lease lasted less than half of the 4.5-second workload.

We kept the [pressure rule](../gp1_demo/pressure_gate.py). Two prior groups of eight requests each must show an increase in local high events and at least 0.1% memory PSI some. At least two requests across those groups must spend over 25 ms on actual service. The [lab actor](../actuator/src/main.rs) now admits a single 160 MiB memory.high setting for a nominal six seconds from a verified 64 MiB starting point. Its ordinary profile still uses two seconds. The study tests both changes together. The data cannot isolate their individual effects.

The kernel throttles work under pressure above memory.high. A higher boundary can let the foreground keep more resident pages. It can also reduce headroom for the competitor. The experiment uses a separate group for each worker and gives the peer a continuous 96 MiB rotating copy job. It counts completed 4 MiB copies in the same scheduled 4.5 seconds. This follows the latency and useful-work trade-off in [Heracles](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/). [Linux memory controller](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [Kernel PSI accounting](https://docs.kernel.org/accounting/psi.html)

## Paired observations

Three sequential boots on the same host used new live sessions, disks and boot order seeds. Both arms launched the same collector, watchdog and Rust socket actor. B observed at 64 MiB. D used the rule and the temporary profile. Each foreground job read and checksummed three 4 MiB regions. The actor verified every admitted setting before the first scheduled arrival. All calculations include both queues and the final responses that finished after the schedule ended. The p95 is the 86th response after sorting all 90 by elapsed time from the planned arrival.

| Boot.block | First | B p95 ms | D p95 ms | Paired change | B jobs | D jobs | Retained | Misses B / D |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1.1 | D | 2260.787 | 57.021 | -97.48% | 3,127 | 5,232 | 167.32% | 90 / 84 |
| 1.2 | B | 2057.843 | 122.672 | -94.04% | 4,170 | 5,709 | 136.91% | 90 / 42 |
| 1.3 | B | 1814.682 | 193.515 | -89.34% | 4,438 | 4,757 | 107.19% | 90 / 53 |
| 2.1 | D | 2043.321 | 436.580 | -78.63% | 6,804 | 4,443 | 65.30% | 87 / 88 |
| 2.2 | D | 1770.257 | 129.950 | -92.66% | 4,094 | 4,890 | 119.44% | 90 / 62 |
| 2.3 | D | 1350.796 | 34.065 | -97.48% | 6,790 | 6,838 | 100.71% | 90 / 18 |
| 3.1 | B | 2188.609 | 61.074 | -97.21% | 6,875 | 7,798 | 113.42% | 90 / 32 |
| 3.2 | B | 1521.133 | 33.697 | -97.78% | 7,219 | 7,083 | 98.12% | 90 / 17 |
| 3.3 | B | 955.370 | 645.349 | -32.45% | 7,401 | 7,853 | 106.11% | 88 / 83 |

We divided each D p95 by B within the same block. The median changes by boot were -94.04%, -92.66%, -97.21%. The median raw p95 was 1814.682 ms for B and 122.672 ms for D. Ratios use the original job counts. The 80% floor is checked by integer comparison before rounding. Peer ratios can exceed 100% when the competing worker completed more copies.

### What the counters say

B recorded a median 909 high events during the foreground burst. D recorded 0. The median of the first 30 responses' p95 changed from 688.360 ms to 83.531 ms. We scored the complete burst. Foreground peak usage during admitted cases reached 147.55 MiB. These figures describe a synthetic 12 MiB job and a synthetic peer on a particular host.

The readiness path took 27.32 to 356.11 ms from decision start to the burst call for admitted D trials. For a fixed-arrival sensitivity analysis, charge this delay to every response on the corresponding side. The median change becomes -79.56%. This includes the extra delay between decision and measurement. The first 16 requests used for admission are outside both estimates.

## Recovery outcomes

Each guest completed three ordinary expiry checks and three watchdog withdrawals against a sleeping worker, covering CPU, memory and I/O. Observed ordinary expiry took 1,984.80 to 2,082.50 ms. Injected audit faults restored the prior control in 304.10 to 508.60 ms from observed application and 0.40 to 102.50 ms from observed permit loss. Each control journal cleared.

Under contention the admitted actions took 6,012.88 to 6,045.73 ms from verified application to observed restoration and journal clearance. The trial harness checked the original value, applied setting, readback at the end of the workload, final restoration and audit outcome. Each loaded fault used a forced request with an audit change after application. This supplies a recovery check even when a gate abstains.

| Boot | Faulted lease to recovery, ms | Permit withdrawal to recovery, ms | Final value |
|---|---:|---:|---:|
| 1 | 910.28 | 28.22 | 64 MiB |
| 2 | 907.50 | 25.72 | 64 MiB |
| 3 | 891.12 | 25.38 | 64 MiB |

The watchdog withdrew all three permits and each actor verified the previous value and removed its pending record. Polling resolution and scheduler delays affect these times. A short permit gap can result from observing both transitions on one poll. Every retained guest reported zero foreground OOM events, 31 Python tests and eight Rust actuator tests. Loaded cases started at 64 MiB. The sleeping RAM control restored its original unlimited high threshold.

## What could change the conclusion?

The [failed pilot](ram-window/pilot.txt) measured one 40.0% background ratio. It also timed the loaded fault after the entire burst. That instrument failure prevented qualification. We kept the failed excerpt, corrected the timing procedure and added a fixed startup interval before all scored pairs. The [plan](RAM_WINDOW_PLAN.md) describes that change. Its effects may matter as much as the profile. Guest restarts share a physical host. A busy host, another working set or a different kernel can change the paired effects. The trial covers rollback after audit failure. An external writer and an actuator crash during a lease remain open cases.

Keep ordinary operation in observation mode. Any new enrollment needs a separate memory budget and a workload-specific peer check. No request can lengthen the actor timer through its payload.

## Background floor

The scheduler study failed the 80% peer floor in boot two, block one. The [fixed worker placement report](RAM_PEER_RESULTS.md) documents a separate test that also fell short of the same floor. Each experiment has its own denominator and adverse case. Keep lab-only enrollment until the minimum passes consistently.
