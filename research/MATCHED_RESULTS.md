# What the revised pressure gate caught on Ubuntu 26.10

For the later 90-job RAM experiment see the [six-second lease](RAM_WINDOW_RESULTS.md) and [separate CPU enrollment](RAM_PEER_RESULTS.md).

**Keep the service in observation mode.** A fixed CPU weight reduced foreground p95 in eight of nine blocks. The revised memory rule caught three sustained slowdowns in a separate, heavier test. Its real leases improved early latency, then lost that advantage over the full window. One competing worker retained only 75.07% of its paired job count.

[Two-page PDF](matched/Ubuntu-26.10.pdf) · [Design](MATCHED_PLAN.md) · [Separate memory plan](RECLAIM_CHECK.md) · [Replay and transcripts](matched/README.md) · [Paired values](matched/results.json) · [Memory check](matched/reclaim.json) · [Earlier pilot](WORKLOAD_RESULTS.md)

## Three independent guest starts, one host

On 27 December 2026 three disposable Ubuntu 26.10 live guests ran sequentially with the same launcher, two vCPUs, 3072 MiB RAM, fresh 512 MiB scratch disks and no network adapter. Each shuffled the resource and arm order. Each ran 36 comparisons and nine controls. Each comparison scheduled 90 requests 50 ms apart after two histories of eight. That gives 9,720 evaluated responses in 27 four-arm blocks, three times the previous window length. Fresh guest starts can still share host caches, hardware and scheduler effects.

A ran the original gate, B observed, C held the fixed value and D ran the revised gate. Every arm ran the same collector, watchdog and Rust listener. CPU hashing competed on one vCPU. RAM used rotating 4 MiB reads and checksums under memory.high with a competing copy worker. I/O used direct reads on the disposable device with IOCost enabled. We measured response time from scheduled arrival, including any queue, after the decision and readback. The median collector plus watchdog consumed 30 ms of CPU per evaluation. This excludes startup, the actuator and decision delay.

### Fixed setting compared with observation

| Resource and setting | B / C median p95, ms | Paired p95 change by boot | Median change | Faster blocks | Least peer work | Misses B / C |
|---|---:|---|---:|---:|---:|---:|
| CPU weight 100 to 150 | 7.962 / 6.745 | −35.11%, −12.14%, −18.26% | −18.26% | 8/9 | 87.57% | 1 / 0 |
| Memory high 64 to 128 MiB | 12.696 / 14.262 | +0.69%, +14.56%, −11.60% | +0.69% | 4/9 | 81.26% | 11 / 27 |
| Device weight 100 to 150 | 2.718 / 2.998 | +88.95%, −4.98%, −24.26% | −4.98% | 6/9 | 79.21% | 0 / 5 |

Each arm scheduled 810 responses per resource. We divided p95 by B within each block, subtracted one and reported the median percentage across blocks. Median latency and median ratio can move in opposite directions. Each peer count covers the same scheduled duration. The predeclared screen requires a median reduction of at least 10% with at least 80% of peer work in every block. Only fixed CPU cleared both. The earlier CPU pilot showed a 12.96% reduction. These short CPU jobs already met almost every deadline. A general service benefit remains unproven.

![Paired p95 change and work retained for the competing worker by boot](matched/pairs.png)

### Did the policies act?

Both policies abstained on all 27 primary comparisons apiece. D versus B changed by −0.10% for CPU, −22.41% for RAM and −10.91% for I/O. All three pairs compared unchanged settings. One D I/O block rose 2,341.53% against B. The spread shows how much timing can vary under identical settings. Every individual ratio, including the early window, appears in the [machine-readable summary](matched/results.json).

| Resource | Legacy vs B | Revised vs legacy | Revised vs fixed | Revised vs B misses per 810 |
|---|---:|---:|---:|---:|
| CPU | −3.03% | +3.85% | +16.85% | 4 vs 1 |
| RAM | −12.34% | −7.13% | −34.30% | 0 vs 11 |
| I/O | +16.96% | +1.91% | +21.47% | 8 vs 0 |

The untreated B window supplied the label. Sustained loss required at least 23 of 90 responses over 25 ms. All 27 were negative, including nine memory windows with at most nine misses each. Both rules rejected all 27. Primary recall is undefined. A pressure-only rule at 1% in both histories would have flagged every CPU and I/O reference. The revised rule rejected all nine deliberate delays. The old rule flagged six. The new rule also flagged one solo RAM case with only four subsequent misses. Even a single foreground cgroup can experience reclaim.

## Why the memory decision changed

The [pilot](WORKLOAD_RESULTS.md) exposed two sustained losses that the previous 1% pressure requirement missed. Its logs lack the prior high-event deltas and active job times needed to replay the new rule. The [new gate](../gp1_demo/pressure_gate.py) counts active work over 25 ms after deliberate sleeps. It needs at least two such misses across 16 requests and both histories must show at least 0.1% memory PSI some and a rise in memory.events high. CPU and I/O each need 1% matching PSI and two active misses in each window. Missing evidence blocks admission. The harness still requires a fresh permit, process identity, bounds and readback for leases.

The kernel exposes cumulative pressure and high-threshold events. The gate thresholds and deadline are experimental choices. The workload measures how well the application progresses while the counters help identify the resource involved. [Pressure accounting](https://docs.kernel.org/accounting/psi.html) · [Control group v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [Research sources](SOURCES.md)

### Separate fourth boot with 12 MiB per request

After a quiet first boot we specified a [memory-only follow-up](RECLAIM_CHECK.md) before launching it. Each job read and hashed three 4 MiB regions. We kept the rule, 64 MiB starting threshold, timing and worker configuration. The three observation histories predicted the next B outcome before any change. Old and revised signals below refer to the very same B evidence. D ran separately in each shuffled block.

| Block | B misses / 90 | Legacy / revised eligibility on B | B → D p95, ms | First 30 change | Full 90 change | Peer work retained |
|---|---:|---|---:|---:|---:|---:|
| 1 | 85 | No / yes | 478.558 → 499.662 | −68.07% | +4.41% | 75.07% |
| 2 | 61 | Yes / yes | 123.021 → 128.605 | −53.85% | +4.54% | 89.51% |
| 3 | 24 | No / yes | 57.669 → 65.806 | −10.26% | +14.11% | 92.59% |

In block one PSI measured 0.320% and 0.266%, with 70 and 80 high events and seven active misses. The former pressure floor suppressed the alert. The new rule caught all three positive B histories. The old rule caught one. This boot supplied zero negative B histories. The large change in baseline p95 across the three blocks limits interpretation. The third case was only one miss over the cutoff.

D admitted and restored three real leases. Each raised memory.high to 128 MiB for up to two seconds. D missed 60, 88 and 27 deadlines. Its early p95 improved in all blocks and its full p95 worsened in all blocks. The first 30 arrivals span 1.5 seconds and may drain after expiry. We lack exact per-request lease overlap. The fixed C threshold also worsened full p95 by 73.70%, 65.16% and 170.92%. The solo and artificial-delay controls each missed all 90 deadlines and showed active memory stalls. This extra boot supplies no clean delay-only comparison.

## Recovery and release

All four boots completed 31 Python and seven Rust actuator tests each. Twelve ordinary expiry cases restored in 1,986.9 to 2,014.3 ms as observed by polling. Twelve injected faults on sleeping targets took 0.1 to 102.0 ms from recorded revocation to observed restoration. Ten additional audit faults under contention restored the previous setting and cleared the journal. Loaded cases check final state and supply no recovery-time bound. All 150 cases reported zero foreground OOM events. All guests powered off.

Keep the gate in the isolated harness. For further qualification, repeat randomized memory trials across independent boots and trace each response against readback and expiry. Require better full-window tail latency and the peer floor together. Include an independent workload and a configured system baseline before considering deployment. The present experiments cover one host, controlled audit failures and synthetic workloads. Competing writers and process crashes remain open.
