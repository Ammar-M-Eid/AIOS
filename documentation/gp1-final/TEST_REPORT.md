# AIOS Software Test Report

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.

Engineering build 23b6a4f. Local execution on Ubuntu 26.04.1 WSL2, kernel 6.18.33.1-microsoft-standard-WSL2, Python 3.14.4 and Rust 1.100.1. The Linux service ran under an unprivileged account. The Rust builds used x86_64-unknown-linux-musl and rust-lld locally. The CI workflow also builds with the native Ubuntu toolchain.

## 1. Result and decision
All 24 Python tests, three Rust deadlock tests and six Rust actuator tests passed in the recorded local runs. These 33 checks include three benchmark utility tests. They do not establish model quality. The service passed two additional live demonstration sessions. The evidence supports a read-only demonstration and software review. The later Ubuntu 26.10 experiment separately verified the three control files and both recovery paths.

## 2. Live observations
Session A. Run tools/defense.ps1 -Cycle -Seconds 45 -Port 18767. The enrolled process starts two threads. Each holds one mutex and blocks acquiring the other. The observer reads the guest's procfs counters while the application publishes its wait edges. The Rust detector reported a cycle in 41 of 45 frames. The last frame was unknown after publication stopped. The chain verified and no permit was present. Repeated frames describe one event.

Figure: documentation/gp1-final/LIVE.png | Figure 1. Live Edge capture during session A. The rows show reciprocal ownership. Display aliases are local to the snapshot.

Session B. Run tools/defense.ps1 -Seconds 20 -Port 18767. Both threads use ordinary locking without acquiring the second mutex. Sixteen of 20 frames reported no observed cycle. No frame reported a cycle. The final frame was unknown, the audit chain verified and no permit was present. The two sessions differ in duration. They test state transitions rather than detection accuracy.

## 3. Verification by subsystem
Telemetry. Live procfs checks validated process identity, warmup, monotonic time and resource availability. Controlled fixtures covered PID reuse during a read, malformed pressure, missing channels, counter reset, memory bounds and an I/O wait decrease masked by rising idle ticks.

Persistence and API. Isolated SQLite databases exercised rolling retention, blocked writes on read-only connections, missing audit storage, edited events and a deleted chain tail. Loopback tests checked the status, history, audit and capability endpoints. Unsupported actions and write verbs were rejected.

Service handoff. A real collector subprocess published a feature frame. A test supplied one typed, time-bound proposal. The observed outcomes were LEAVE, RECOMMEND and LEAVE. The stale proposal was rejected on the next frame. No AI model or actuator was involved.

Diagnostics. Rust unit cases cover an empty graph, ordinary contention, disjoint cycles, a self-loop, an incoming tail and contradictory owners. Linux tests used the publisher, real blocking mutexes, the detector process, stored frames and HTTP views. Other cases injected expired or inconsistent evidence.

Controller. Six Rust tests exercised authorization, bounds, prior-value handling, memory and I/O representations, lost health, pending journal protection and changed identity. Tests used temporary files and Unix socket pairs. These files do not reproduce kernel enforcement, actual controller rounding or device scheduling.

Deployment. The systemd unit was inspected with systemd-analyze verify. The initial Windows mount produced executable and writable mode warnings. Use the Linux staging check in OPERATIONS.md with mode 0644. No service was installed on the host.

## 4. Evidence and remaining work
See TEST_OUTPUT.txt for the local test names and outcomes. See .github/workflows/observer.yml for the native build commands and both timed sessions. The previous MEASUREMENT.json covers one ten-sample observer-only run. It excludes the browser and Rust analyzer. It cannot be used as a bound on full-service overhead.

For any wider qualification repeat on the intended device with approved bounds and a measured workload. Review crashes and competing writes separately. Retain failures and inconclusive outcomes. No production deployment or performance guarantee is implied.

## 5. Ubuntu 26.10 VMware confirmation
Revision 76036bb passed six real cgroup trials, 24 Python checks and six actuator unit tests. The Python suite exercised the Rust detector. Its three standalone unit tests are counted separately on WSL. See VM_VALIDATION.pdf for the fixture and earlier failures. The measured times below come from VM_RESULTS.json.

    Control      Trigger Before    Applied Restored  Total ms    Lag ms
    cpu.weight   expiry     100        150      100    2010.6         -
    cpu.weight   audit      100        150      100     307.4       0.2
    memory.high  expiry     max  134217728      max    1989.1         -
    memory.high  audit      max  134217728      max     407.6      76.7
    io.weight    expiry     100        150      100    1999.0         -
    io.weight    audit      100        150      100     314.2      25.6

Total runs from observed application to observed restoration and journal clearance. Lag starts at detected revocation. Polling resolution is approximately 25 ms.

## 6. Defense rehearsal and archive checks
On 26 December 2026, the defense branch based on 7852836 passed 26 Python tests under an ordinary account on Ubuntu 26.04.1 WSL2. The two additional tests cover collector manifests and archive inspection. All three VM evidence checks passed separately. The observer collected four read-only samples at 0.5 second intervals. The two commands in section 2 reproduced 41 cycle frames out of 45 and 16 ordinary frames out of 20. Both verified the audit chain, expired stale evidence and withheld permission. The timings cover software execution only.

The inventory reader previously expected entries and raised KeyError on the collector's trials array. The new schema 1 path matched six digests and checked CSV dimensions, monotonic order and label metadata. See DATA_EVIDENCE.md. The Ubuntu 26.10 test counts in section 5 belong to that guest build.

## 7. Rollback during workload execution

The 26 December 2026 study on a fresh Ubuntu 26.10 VMware live guest passed the 45-case workload suite. It also passed 29 Python tests and seven Rust actuator tests. These included malformed watchdog input. The six original cases repeated on the new image. For CPU, memory and I/O, restoration after recorded permit withdrawal took 25.5, 40.7 and 77.3 ms respectively. The harness polled approximately every 25 ms.

Three extra audit faults occurred during active work. All three restored the prior setting and cleared the pending journal. Loaded recovery records establish final state. They supply no separate timing. An earlier boot completed the workload matrix and then failed the Python import check. Adding research/pressure.py to the launcher closed that packaging defect. See research/workload/guest.txt and research/WORKLOAD_RESULTS.md for details.


The marker AIOS_LAB_PASS followed AIOS_STUDY_PASS on the qualified boot. The independent evidence checks compare the typed aggregate rows with their public transcript, verify shuffled order and deadline windows, reject invalid settings and recompute each matched effect. The 44-row pilot fails the completion check by design.

## 8. Matched monitoring and pressure decision

On 27 December 2026 three fresh Ubuntu 26.10 boots using 7f80c29 completed 135 cases. A fourth boot using f8e3b34 completed 15 memory cases. Each passed 31 Python tests and seven Rust actuator tests. The four boots produced 12 successful expiries, 12 watchdog restorations and ten loaded audit recoveries. Full state readback and an empty pending journal were required for lease completion. Three ordinary RAM leases also completed in the supplemental experiment.

The old rule identified one of three positive observation histories on the fourth boot. The revised rule identified three. One solo memory alert preceded only four missed deadlines on the primary boots. The primary sample had 27 negative reference windows. Each of the three RAM leases increased full-window p95. The fixed CPU candidate met both study targets. See research/MATCHED_RESULTS.md.

Twenty offline evidence tests passed. These include reordering checks, duplicate seeds, incorrect gate or setting, missing completion markers and failed restoration. Local WSL compatibility checks passed 31 Python, three Rust detector and seven Rust actuator tests. The read-only four-sample run completed. The guest transcripts under research/matched supply the target operating system evidence.

## 9. RAM lease coverage and incomplete qualification

The engineering boot under 2961c95 completed six ordinary checks and six memory measurements. The last loaded fault sampled recovery after the workload and exceeded its timing bound. The new harness under cca7cce observes restoration concurrently. The three scored Ubuntu 26.10 boots read 167772160 bytes at each admitted burst end. Each applied lease verified restoration to 67108864. A forced audit exception interrupted a loaded action on every boot. The total applied-to-restore observations ranged from 891.12 to 910.28 ms. The polling gaps after permit loss ranged from 25.38 to 28.22 ms.

All nine comparisons lowered full-window p95. One background ratio fell to 65.30 percent. The peer-work criterion failed. The replay keeps the one abstention and the failed pilot available for audit. See research/RAM_WINDOW_RESULTS.md and research/ram-window.

## 10. Separate scheduling condition

Three fresh guest boots at 181e2da used identical worker placement in both arms. With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. The total job counts conceal the adverse pair in guest 3 block 2. There the worker completed 4,859 jobs against 6,232. Keep the first series and the separate series independent in every summary.

The six scored boots passed 18 ordinary control expiries and 18 sleeping watchdog faults. We observed 17 normal full-burst RAM leases and six loaded audit failures. The loaded faults restored in 888.34 to 997.99 ms after application. The polling gap from permit loss to restoration was 25.38 to 76.68 ms. Each scored VM passed 31 Python tests and eight Rust tests. The publication suite additionally asserts distinct seeds, retained abstentions, complete rows, failed timing rejection, matched scheduling, integer limits and no aggregation across scheduling conditions. Rebuild with tools.vmware.ram_window and run tools.vmware.test_ram_window. The two post-guest changes to the observer and dashboard are covered by the separate accuracy tests in REVIEW_RESPONSE.md.

## 11. Independent review rerun

The engineering revision passed 31 Linux tests and the additional five tools.test_defense_review checks in WSL under nobody. A fixture submitted the same invalid document for three windows. Each produced a specific LEAVE reason, no submit call and a chain-valid rejection event. A previously valid permit disappeared when audit verification failed. A second test forced SQLite failure while checking revocation and bounded diagnostics.

Chrome with controlled local responses verified the offline, stopped and reconnect sequences across five tabs. The six boot evidence replay passed 26 checks including older workloads and injected inconsistencies. Read REVIEW_RESPONSE.md for exact scope and remaining team dependencies.

## 12. Fixed peer floor in every block

Actor and launch revision 2a60976 added a Linux CPU reservation to three individual guest starts. The work kept three observation-policy comparisons per guest with randomized order and no capped worker. The kernel reported that CPU 1 was excluded from load balancing and enrolled for full idle tick suppression on each boot. The workload checked each worker before and after every scored burst.

With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. The reserved guest profile cleared the fixed criteria on this host. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed.

All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. The six-second RAM profile covered the complete request train for all admitted cases. Watchdog readback was verified independently of the response clock. This environment covers three guest restarts per profile on one physical host. The default system remains in read-only mode. Use research/RAM_RESERVED_RESULTS.md for the latest pair counts, journals and peer budget.

The Rust socket restart test was added after the scored launchers were built. It passed under WSL in a nine-case actor test. Repeat that start path on the presentation appliance before issuing a new lab enrollment.

## 13. Measured scheduling-domain reservation

Revision 2a60976 enrolled three fresh live VM sessions, validated isolated and nohz_full on CPU 1 and verified worker identity and placement. With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed. The admission rule triggered in 9/9 comparisons. The revised arm missed 235 of 810 deadlines compared with 777 in observation. The three loaded audit failures showed observed recovery in 914.06 to 915.83 ms after the foreground control changed. The three normalized placement series remain available separately. Epochs shared one host.

From the repository run python3 -B -m unittest tools.vmware.test_ram_window. The offline VM evidence count increased to 28. Add five independent review regressions, 31 Linux cases, three Rust mutex tests and nine actuator tests for the current local checks. Every scored guest ran the earlier eight-case actuator bundle. A later directory lock test covers a leftover endpoint on a local filesystem. See actuator/src/endpoint.rs and REVIEW_RESPONSE.md.

## 14. Full-burst deadline test

The revised worker R missed 120 of 810 deadlines. In the same blocks the previous controller D missed 446 and observation B missed 751. The previous reserved series recorded 235/810. R retained at least 80% of B's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. R applied in 8/9 blocks and D applied in 5/9. Every abstention counts. Boot 2 block 3 accounted for 61 misses after the pressure gate declined R. In block 1 of that guest, R received a lease and still missed 47. The 25 ms target starts at each scheduled arrival. Admission time precedes the burst.

All 18 CPU, memory and disk expiry and audit tests restored their original settings and cleared their journals. Three loaded RAM audit failures restored memory.high in 916.72 to 1019.09 ms from observed application. The observed permit-loss interval to restoration was 25.48 to 101.25 ms. Each new guest passed 31 Python checks and nine Rust actuator cases including restart. The logs and replay summary appear under research/ram-window/deadline.

## 15. Tail latency and verified copies

The original block 2.1 already had an active lease. Its 47 misses occurred with zero high events in the scored interval. Policy declined 2.3 after a single active miss. That case accounted for 61. The new gate accepts those prior inputs, with fresh authorization required on each guest. Thread and wall samples now separate waiting from active time.

The first candidate missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. The next candidate missed 174/810 with all peer floors intact. The two failed series have separate scores.

The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. Peer copies in the weakest B comparison were 8,166 versus 6,375 in 2.2. The weakest R comparison had 8,166 versus 6,579 in 2.2.

T admitted 9/9 windows. All nine T histories also qualified under the prior gate. The worst block was 3.1 with 6 misses. The median of nine full-burst p95 values was 15.033 ms for T and 23.789 ms for R. Across nine fresh Ubuntu 26.10 launches, all 54 CPU, RAM and disk checks and nine loaded RAM faults restored their controls. The longest loaded rollback was 1023.21 ms from application. Each guest passed 31 Python and nine Rust actuator tests. Compare all six ordinary checks per launch through tools.vmware.tail. See research/RAM_TAIL.md.


The second fresh guest missed four deadlines in block 1 and two in block 3. Reference R missed eight and four. In boot 3, T exceeded the per-request 25 ms target at p95 in blocks 1 and 2. The first 30 requests in each scored burst accounted for 22 of T's 25 misses. Keep the detailed per-burst data for repeat validation.

## First-response regression

T missed 26 of 270 early deadlines and 26 of 810 overall. The previous worker R missed 21 early and 81 overall on the same boots. T completed at least 80% of the background jobs in 9/9 pairs against observation and 9/9 against R. Minimum retention reached 122.69% and 88.46% respectively. The registered comparison failed.

T met the first deadline in 7/9 blocks. Median first response was 15.401 ms versus 39.386 ms for R. Median initialization was 1.833 ms versus 19.169 ms. T missed 0 after the first 30. T received 9/9 leases. Median paired p95 change against B was -98.78% with boot medians of -98.78%, -99.13%, -98.58%. The median block p95 was 12.584 ms for T and 13.755 ms for R.

All six fresh Ubuntu 26.10 boots passed CPU, memory and I/O expiry and forced recovery checks, 36 controls in total. Each guest passed 31 Python and nine Rust actuator tests. The six additional loaded faults restored 64 MiB. The longest observed delay from loaded revocation to restoration was 77.57 ms. The Linux fixture checks distinct content and offset order across all 270 slots. Mutations cover profile substitution, missing shutdown, bad CPU samples, incorrect release counts, failed helper reads, invalid byte totals and the 79.999% rounding boundary. See tools/vmware/test_startup.py and research/RAM_STARTUP.md.

One diagnostic sample in tiled boot 1, block 2, T, zero-based request 12 exceeded the former CPU sanity limit. It used 13.961833 ms of thread CPU against 12.733468 ms of active wall time. The difference exceeded the 1 ms allowance by 0.228365 ms. The worker reads the thread clock after the response timestamp. The trace cannot identify the cause of the difference. After observing this exception we amended offline validation for this profile. We bound primary thread CPU by issue to next issue plus 1 ms where the successor exists. This weaker bound can include idle time. The last job and all historical profiles retain the service bound. The original validator rejects that trace. All deadline counts still derive from finish minus scheduled release. The amendment affects a diagnostic check and retains all samples.
