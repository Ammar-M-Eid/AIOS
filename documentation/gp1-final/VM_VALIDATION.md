# Ubuntu 26.10 control and rollback

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.

26 December 2026 | AIOS GP1 | Revision 76036bb | VMware Workstation

Six of six trials passed. The kernel returned the requested value and then the original value in every trial. The Rust actuator recorded verification and restoration and cleared the pending journal each time. The independent watchdog withdrew all three faulted permits before lease expiry.

## Kernel readings
    Control      Trigger Before    Applied Restored  Total ms    Lag ms
    cpu.weight   expiry     100        150      100    2010.6         -
    cpu.weight   audit      100        150      100     307.4       0.2
    memory.high  expiry     max  134217728      max    1989.1         -
    memory.high  audit      max  134217728      max     407.6      76.7
    io.weight    expiry     100        150      100    1999.0         -
    io.weight    audit      100        150      100     314.2      25.6

Total measures time from first observed application to observed restoration with the pending journal cleared. Lag starts at observed permit removal. The harness polls about every 25 ms. Both transitions can occur between polls. A small lag can mean both states were visible at the same poll. These single observations cannot establish worst-case latency.

## Method and interpretation
The live guest ran Linux 7.3.0-9-generic, systemd 261.3 and Python 3.14.8 with two vCPUs, 3072 MiB RAM, loopback only and a 512 MiB scratch disk. The helper CD used a cached extraction of the local desktop ISO and Linux musl binaries. The operating system ran without persistence.

For each trial the fixture placed one sleep process in a new delegated cgroup. The collector accepted a fresh explicit proposal. A separate non-root Rust process verified identity and applied the setting. The normal lease lasted two seconds. For audit trials the harness changed one event in a disposable database after readback. The watchdog detected the broken chain and revoked the permit. The actor restored early.

CPU and I/O weights express relative shares. The I/O fixture enabled IOCost on device 8:0 and established an explicit weight of 100. The memory threshold is 128 MiB in bytes. Restoring max removes that threshold. No stress load, throughput measurement, crash test or model inference was involved.

## Reproduction and failure history
The first boot lacked HOME for numeric accounts and the kernel rejected device weights with IOCost disabled. The next passed the six controls but omitted two Python utility imports. The corrected run passed both suites. Unrelated SSSD socket dependencies failed during live boot. Shutdown reported busy mounts after the final pass marker and the VM powered off. See tools/vmware/README.md, VM_RESULTS.json and TEST_OUTPUT.txt. Kernel reference at https://docs.kernel.org/admin-guide/cgroup-v2.html

## Loaded follow-up

The later 45-case boot repeated the six controller checks using the updated permit parser. Each expiry and audit case restored its value. Foreground latency, missed deadlines and competing jobs now appear in research/WORKLOAD_RESULTS.md. Three loaded watchdog interruptions also passed. The original cases above retain their own measurements. The 44-row prefix and a second matrix with a subsequent import error are documented separately in research/WORKLOAD_PLAN.md.

## Fresh starts on 27 December 2026

Three sequential Ubuntu 26.10 boots used 7f80c29. Revision f8e3b34 added a fourth memory-only comparison with unchanged gate thresholds. Each fresh guest reported kernel 7.3.0-9-generic, Python 3.14.8, six control checks, 31 Python and seven Rust actuator passes. All four powered off. See research/matched for the individual control rows and trial schedules.

Across four boots, the 12 ordinary lease observations spanned 1986.9 to 2014.3 ms. The 12 watchdog revocation lags spanned 0.1 to 102.0 ms. The ten additional loaded faults verified permit withdrawal, readback and journal clearance. The harness checks these end states without recording their transition times under contention. Three admitted RAM leases restored memory.high from 128 to 64 MiB. The sleeping tests began at max. Preserve these distinct initial states during replay.

## RAM lease coverage and protected-peer enrollment

A disposable qualification guest ran the original six controls and six paired windows. It failed the loaded fault timing assertion. The monitor had sampled only after all arrivals drained. With concurrent polling, three fresh VM starts completed the unrestricted RAM case on Ubuntu 26.10. The Rust application profile ran through the entire scored burst each time the gate admitted it. An observed setting of 167772160 then returned to 67108864. Three loaded watchdog checks required early recovery. The first series recorded 891.12 to 910.28 ms from verified change to observed recovery. The ordinary two-second guest smoke cases still covered CPU, RAM and I/O. See research/ram-window and research/RAM_WINDOW_PLAN.md for the controls and the protocol correction.

## Separate guest CPUs

Three additional isolated boots used 181e2da. The foreground and monitoring services used CPU 0, while an uncapped rotating 4 MiB background loop used CPU 1. Both observation and active measurements used that placement. With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen.

The six scored boots passed 18 ordinary control expiries and 18 sleeping watchdog faults. We observed 17 normal full-burst RAM leases and six loaded audit failures. The loaded faults restored in 888.34 to 997.99 ms after application. The polling gap from permit loss to restoration was 25.38 to 76.68 ms. The default expiry checks took 1984.80 to 2082.50 ms. The 18 idle permit losses led to observed recovery in 0.10 to 102.50 ms from detected withdrawal. These times include polling effects.

Review research/ram-window/peer for the seven workload rows and six control records in each launch. Kernel 7.3.0-9-generic and Python 3.14.8 appeared in the guest serial excerpts. Every scored suite finished and powered off. WSL supplied development checks only.

## Guest scheduling domain checks

Actor and launch revision 2a60976 added a Linux CPU reservation to three individual guest starts. The work kept three observation-policy comparisons per guest with randomized order and no capped worker. The kernel reported that CPU 1 was excluded from load balancing and enrolled for full idle tick suppression on each boot. The workload checked each worker before and after every scored burst.

With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. The reserved guest profile cleared the fixed criteria on this host. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed.

All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. The six-second RAM profile covered the complete request train for all admitted cases. Watchdog readback was verified independently of the response clock. This environment covers three guest restarts per profile on one physical host. The default system remains in read-only mode. Use research/RAM_RESERVED_RESULTS.md for the latest pair counts, journals and peer budget.

The Rust socket restart test was added after the scored launchers were built. It passed under WSL in a nine-case actor test. Repeat that start path on the presentation appliance before issuing a new lab enrollment.

## Reserved CPU deadline trials

Three additional Ubuntu 26.10 boots of a0541d4 on one host each ran three B/D/R blocks and one loaded fault. Each guest had two CPUs, a blank 512 MiB disk, 3072 MiB RAM and no network. All tests passed in each guest, including the ninth Rust restart case.

The revised worker R missed 120 of 810 deadlines. In the same blocks the previous controller D missed 446 and observation B missed 751. The previous reserved series recorded 235/810. R retained at least 80% of B's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed.

All 18 CPU, memory and disk expiry and audit tests restored their original settings and cleared their journals. Three loaded RAM audit failures restored memory.high in 916.72 to 1019.09 ms from observed application. The observed permit-loss interval to restoration was 25.48 to 101.25 ms.

## Fresh launches for RAM tail validation

Images from 54cf8f8, c4ec4a0 and 00ef763 each ran on three fresh offline Ubuntu 26.10 guests. Each guest had two vCPUs, a fresh 512 MiB disk and 3072 MiB RAM. All arms retained 50 ms spacing and 90 scheduled 12 MiB responses. The primary and the actor used guest CPU 0. During an enrolled T run the foreground helper shared guest CPU 1 with the competing loop.

The first candidate missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. The next candidate missed 174/810 with all peer floors intact. The two failed series have separate scores.

The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed.

Across nine fresh Ubuntu 26.10 launches, all 54 CPU, RAM and disk checks and nine loaded RAM faults restored their controls. The longest loaded rollback was 1023.21 ms from application. Each guest passed 31 Python and nine Rust actuator tests. The direct peer retained ownership of its view through a forced fault. Independent Rust readback confirmed 64 MiB after permit loss. See research/RAM_TAIL.md for raw counts and limits.

## Six independent Ubuntu 26.10 startups

The original launcher 6a2efc0 missed 49 early and 75 overall. The next three launches used fbe39f5. Both cohorts retained all 90 requests per arm and all three forced errors. T missed 26 of 270 early deadlines and 26 of 810 overall. The previous worker R missed 21 early and 81 overall on the same boots. T completed at least 80% of the background jobs in 9/9 pairs against observation and 9/9 against R. Minimum retention reached 122.69% and 88.46% respectively. The registered comparison failed.

All six fresh Ubuntu 26.10 boots passed CPU, memory and I/O expiry and forced recovery checks, 36 controls in total. Each guest passed 31 Python and nine Rust actuator tests. The six additional loaded faults restored 64 MiB. The longest observed delay from loaded revocation to restoration was 77.57 ms.

For the bounded reader, the three loaded fault leases lasted 898.960, 912.610, 895.860 ms. Restoration followed permit revocation by 25.450, 25.750, 0.260 ms respectively. Read research/RAM_STARTUP.md for all block orders, timings, interpretation and the replay amendment. Source traces live in research/ram-window/startup and research/ram-window/tiles.
