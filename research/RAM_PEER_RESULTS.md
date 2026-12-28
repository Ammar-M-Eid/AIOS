# RAM latency with separate guest CPU lanes

The [subsequent guest reservation](RAM_RESERVED_RESULTS.md) used separate boots and the original scoring rule. The following results stay in their initial scheduling condition.

**With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen.**

In boot 3 block 2 we counted 4,859 background copies against 6,232. That pair needed at least 4,986 copies to qualify. Full-window latency in the same pair fell from 1,306.002 ms to 101.678 ms. The default-scheduling minimum was 65.30%. We cannot attribute the difference between series to placement because the host ran them at different times.

The revised setting covered all nine scored bursts. The foreground missed the 25 ms target 376 times out of 810 under D and 792 under B. Read the [full placement protocol](RAM_WINDOW_PLAN.md) before comparing these values with the earlier test.

[Two-page results](ram-window/peer/RAM-window.pdf) · [Frozen design and pilot correction](RAM_WINDOW_PLAN.md) · [All pairs](ram-window/peer/summary.json) · [Replay](ram-window/README.md) · [Previous study](MATCHED_RESULTS.md)

## Why change the actuator?

The [previous 12 MiB experiment](RECLAIM_CHECK.md) caught all three positive histories. A two-second change to 128 MiB lowered early latency but raised the p95 across all 90 arrivals. That setting left little headroom for a 32 MiB resident foreground allocation, a rotating 96 MiB file cache and the additional read buffers. The previous lease lasted less than half of the 4.5-second workload.

We kept the [pressure rule](../gp1_demo/pressure_gate.py). Two prior groups of eight requests each must show an increase in local high events and at least 0.1% memory PSI some. At least two requests across those groups must spend over 25 ms on actual service. The [lab actor](../actuator/src/main.rs) now admits a single 160 MiB memory.high setting for a nominal six seconds from a verified 64 MiB starting point. Its ordinary profile still uses two seconds. The study tests the two changes together. It cannot attribute a specific fraction of the improvement to each.

The kernel throttles work under pressure above memory.high. A higher boundary can let the foreground keep more resident pages. It can also reduce headroom for the competitor. The experiment uses a separate group for each worker and gives the peer a continuous 96 MiB rotating copy job. It counts completed 4 MiB copies in the same scheduled 4.5 seconds. This follows the latency and useful-work trade-off in [Heracles](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/). [Linux memory controller](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [Kernel PSI accounting](https://docs.kernel.org/accounting/psi.html)

## Paired observations with one worker per vCPU

[The default-scheduler series](RAM_WINDOW_RESULTS.md) failed the background floor in boot 2. For this separate follow-up the fixture puts the RAM workload and all three monitors on CPU 0 and the background process on CPU 1 before sampling. We verify both worker masks before and after each evaluation. The same affinity applies to observation and treatment. The background loop is saturated throughout. This setup can still share host CPU, virtual interrupts and memory bandwidth.

Three sequential boots on the same host used new live sessions, disks and boot order seeds. Both arms launched the same collector, watchdog and Rust socket actor. B observed at 64 MiB. D used the rule and the temporary profile. Each foreground job read and checksummed three 4 MiB regions. The actor verified every admitted setting before the first scheduled arrival. All calculations include both queues and the final responses that finished after the schedule ended. The p95 is the 86th response after sorting all 90 by elapsed time from the planned arrival.

| Boot.block | First | B p95 ms | D p95 ms | Paired change | B jobs | D jobs | Retained | Misses B / D |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1.1 | D | 2272.274 | 204.127 | -91.02% | 6,293 | 7,796 | 123.88% | 90 / 85 |
| 1.2 | D | 1627.066 | 72.329 | -95.56% | 8,733 | 7,075 | 81.02% | 90 / 55 |
| 1.3 | D | 887.511 | 22.713 | -97.44% | 8,743 | 9,111 | 104.21% | 75 / 2 |
| 2.1 | D | 2227.754 | 118.964 | -94.66% | 7,900 | 8,446 | 106.91% | 90 / 40 |
| 2.2 | D | 1620.483 | 28.607 | -98.23% | 8,540 | 8,084 | 94.66% | 90 / 13 |
| 2.3 | D | 1074.619 | 43.163 | -95.98% | 8,162 | 7,676 | 94.05% | 88 / 18 |
| 3.1 | B | 2239.137 | 131.091 | -94.14% | 5,940 | 5,371 | 90.42% | 90 / 77 |
| 3.2 | B | 1306.002 | 101.678 | -92.22% | 6,232 | 4,859 | 77.97% | 89 / 66 |
| 3.3 | B | 1273.507 | 54.308 | -95.74% | 6,465 | 8,070 | 124.83% | 90 / 20 |

We divided each D p95 by B within the same block. The median changes by boot were -95.56%, -95.98%, -94.14%. The median raw p95 was 1620.483 ms for B and 72.329 ms for D. Ratios use the original job counts. The 80% floor is checked by integer comparison before rounding. Peer ratios can exceed 100% when the competing worker completed more copies.

### What the counters say

B recorded a median 911 high events during the foreground burst. D recorded 0. The median of the first 30 responses' p95 changed from 664.820 ms to 72.329 ms. We scored the complete burst. Foreground peak usage during admitted cases reached 147.34 MiB. These figures describe a synthetic 12 MiB job and a synthetic peer on a particular host.

The readiness path took 25.41 to 310.03 ms from decision start to the burst call for admitted D trials. For a fixed-arrival sensitivity analysis, charge this delay to every response on the corresponding side. The median change becomes -84.15%. This includes the extra delay between decision and measurement. The first 16 requests used for admission are outside both estimates.

## Recovery outcomes

Each guest completed three ordinary expiry checks and three watchdog withdrawals against a sleeping worker, covering CPU, memory and I/O. Observed ordinary expiry took 2,002.70 to 2,038.60 ms. Injected audit faults restored the prior control in 278.50 to 622.10 ms from observed application and 0.10 to 77.20 ms from observed permit loss. Each control journal cleared.

Under contention the admitted actions took 6,012.17 to 6,094.91 ms from verified application to observed restoration and journal clearance. The trial harness checked the original value, applied setting, readback at the end of the workload, final restoration and audit outcome. Each loaded fault used a forced request with an audit change after application. This supplies a recovery check even when a gate abstains.

| Boot | Faulted lease to recovery, ms | Permit withdrawal to recovery, ms | Final value |
|---|---:|---:|---:|
| 1 | 888.34 | 25.40 | 64 MiB |
| 2 | 892.28 | 25.41 | 64 MiB |
| 3 | 997.99 | 76.68 | 64 MiB |

The watchdog withdrew all three permits and each actor verified the previous value and removed its pending record. Polling resolution and scheduler delays affect these times. A short permit gap can result from observing both transitions on one poll. Every retained guest reported zero foreground OOM events, 31 Python tests and eight Rust actuator tests. Loaded cases started at 64 MiB. The sleeping RAM control restored its original unlimited high threshold.

## What could change the conclusion?

The [failed pilot](ram-window/pilot.txt) measured one 40.0% background ratio. It also timed the loaded fault after the entire burst. That instrument failure prevented qualification. We kept the failed excerpt, corrected the clock and added a fixed startup interval before all scored pairs. The [plan](RAM_WINDOW_PLAN.md) describes that change. Its effects may matter as much as the profile. Guest restarts share a physical host. A busy host, another working set or a different kernel can change the paired effects. The trial covers rollback after audit failure. An external writer and an actuator crash during a lease remain open cases.

Keep ordinary operation in observation mode. Any new enrollment needs a separate memory budget and a workload-specific peer check. No request can lengthen the actor timer through its payload.

## Background floor

The [decision protocol](RAM_WINDOW_PLAN.md) requires 80% of competing jobs in every pair. Both enrollment conditions fell short once. Keep the strongest reported improvement and the weak peer outcome together. This regression is recorded by the [peer test](../tools/vmware/test_ram_window.py). Keep the setting lab-only. Independent replication should measure host scheduling and background worker time alongside memory pressure in both process groups.
