# AIOS Software Test Report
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
