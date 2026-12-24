# AIOS Software Test Report
Engineering build 23b6a4f. Local execution on Ubuntu 26.04.1 WSL2, kernel 6.18.33.1-microsoft-standard-WSL2, Python 3.14.4 and Rust 1.100.1. The Linux service ran under an unprivileged account. The Rust builds used x86_64-unknown-linux-musl and rust-lld locally. The CI workflow also builds with the native Ubuntu toolchain.

## 1. Result and decision
All 24 Python tests, three Rust deadlock tests and six Rust actuator tests passed in the recorded local runs. These 33 checks include three benchmark utility tests. They do not establish model quality. The service passed two additional live demonstration sessions. The evidence supports a read-only demonstration and software review. Live cgroup behavior remains unqualified.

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

Before controller qualification, obtain a disposable delegated guest, identify its owner and device, agree per-resource bounds and a rollback procedure, and record the prior state. Review one resource at a time. Verify actual readback, recovery, independent stop conditions and workload impact. Retain failures and inconclusive outcomes. No production deployment or performance guarantee is implied.
