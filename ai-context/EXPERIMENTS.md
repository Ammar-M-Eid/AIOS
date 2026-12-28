# Experiments

**Ubuntu 26.10 RAM startup still missed 26 of 810 deadlines.** The smaller buffers cut median first response from 43.64 to 15.40 ms across the archived and fresh series. Seven of nine first requests met 25 ms. Early misses rose from 22 to 26. The two opening bursts on boots 2 and 3 accounted for 20 losses. All 540 later requests met their deadlines.

The candidate retained at least 88.46% of the previous worker's copies and 122.69% of observation in every pair. The median block p95 was 12.58 ms. The previous worker recorded 21 early and 81 total misses on the same three boots. The candidate failed both historical deadline targets and the paired early target. Keep the previous worker as the reference. The rejected general queue missed 75 deadlines on three separate boots.

[Boot-by-boot study](../research/RAM_STARTUP.md) | [Results PDF](../research/ram-window/RAM-startup.pdf) | [Recomputed counts](../research/ram-window/tiles/summary.json)

**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../research/RAM_TAIL.md) · [Three-page comparison](../research/ram-window/RAM-tail.pdf) · [Timing summary](../research/ram-window/split/summary.json) · [Rejected trial](../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../research/RAM_DEADLINES.md) · [One-page results](../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../research/ram-window/deadline/summary.json)



**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../research/MATCHED_RESULTS.md) and [reproducible evidence](../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

The [VMware test record](../documentation/gp1-final/VM_VALIDATION.md) covers normal lease expiry and watchdog revocation for CPU, RAM and device I/O. Repeat with [the isolated runner](../tools/vmware/README.md).

[Data evidence](../documentation/gp1-final/DATA_EVIDENCE.md) separates reported representation results from live WSL observations. Run the unit tests and demo described in [demo instructions](../gp1_demo/README.md). The detection scaffold requires independently labeled, run-grouped data and scikit-learn. No resource model has been evaluated on project data.

## Matched evidence boundary

Use [7f80c29 design](../research/MATCHED_PLAN.md) for 108 paired-arm observations and 27 diagnostics. The [f8e3b34 follow-up](../research/RECLAIM_CHECK.md) supplies 12 paired-arm observations and three diagnostics. Recompute the primary paired summary separately from the memory qualification. The boot is the independent guest restart and the randomized block is the comparison unit.

## RAM lease comparison

The [rules](../research/RAM_WINDOW_PLAN.md) cover three fresh guests with three B versus D pairs and a loaded F run each. Use the [replay tool](../tools/vmware/ram_window.py) and [field guide](../research/ram-window/README.md). Keep the timing pilot separate. Score all 90 responses including abstentions. Each competing worker has 4.5 seconds. One failure to retain 80% prevents admission.

## Deadline evidence

The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. R applied in 8/9 blocks and D applied in 5/9. Every abstention counts. Boot 2 block 3 accounted for 61 misses after the pressure gate declined R. In block 1 of that guest, R received a lease and still missed 47. The 25 ms target starts at each scheduled arrival. Admission time precedes the burst. All 18 CPU, memory and disk expiry and audit tests restored their original settings and cleared their journals. Three loaded RAM audit failures restored memory.high in 916.72 to 1019.09 ms from observed application. The observed permit-loss interval to restoration was 25.48 to 101.25 ms.

## Three separate tail studies

The first candidate missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. The next candidate missed 174/810 with all peer floors intact. The two failed series have separate scores. T admitted 9/9 windows. All nine T histories also qualified under the prior gate. The worst block was 3.1 with 6 misses. The median of nine full-burst p95 values was 15.033 ms for T and 23.789 ms for R. Across nine fresh Ubuntu 26.10 launches, all 54 CPU, RAM and disk checks and nine loaded RAM faults restored their controls. The longest loaded rollback was 1023.21 ms from application. Each guest passed 31 Python and nine Rust actuator tests.
