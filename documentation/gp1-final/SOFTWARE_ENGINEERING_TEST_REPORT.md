# Closeout test report

The scoring revision was [f28dadd](https://github.com/Ammar-M-Eid/AIOS/commit/f28dadd062db6af69454a7c9e4f5d25d8e96100c). The software branch follows the [normal PR 15 merge](https://github.com/Ammar-M-Eid/AIOS/commit/5d7812d23396f2237125b561ff95def5cdb0343f). The [Linux check after merge](https://github.com/Ammar-M-Eid/AIOS/actions/runs/52395333908) passed. Historical fixture counts belong to their own source revisions.

## Executed matrix

Counts within a cell are pass / fail / skip. A rerun is a repeated observation of the same tests.

| Scope | Windows Python 3.12 | WSL2 Ubuntu 26.04.1 | VMware Ubuntu 26.10 |
|---|---|---|---|
| Application discovery | 40 / 0 / 15 | 55 / 0 / 0 | 55 / 0 / 0 in second control image |
| Offline replay and defense | 62 / 0 / 6 | 68 / 0 / 0 | Outside the guest package |
| Detector unit tests | Linux-only | 4 / 0 / 0 | Static binary exercised from Python |
| Actuator fixtures | Linux-only | 14 / 0 / 0 | 14 / 0 / 0 in both smoke guests |
| PR 15 confirmation | Original scorer and redacted replay | Aggregate replay | Each of B, R and T passed 41 Python and nine actuator tests |
| Safety R1 | [Offline result parser](../../tools/vmware/results.py) | Built test and release Rust | 54 / 0 / 0. All six readback and rollback checks passed. |
| Safety R2 | [Control rows](CLOSEOUT_CONTROLS.json) | Updated collector and tests | 55 / 0 / 0. All six controls returned to their initial values. |

Windows skipped Linux process, socket, identity and native detector checks. CI and WSL ran the Linux checks. The initial WSL application discovery ran under root. Two child launches were rejected by the unprivileged-account requirement. The corrected Linux invocation used nobody, a build in the isolated Linux tree and detector installation before discovery. Both detector release and locked actuator builds, locked tests and Rust formatting passed. Artifacts were built with Rust 1.101 and linked statically against musl for the guest. The WSL observer probe uses four frames at 0.5 s. Both 16 s defense commands checked finite output, stale evidence and absence of a permit.

The guest at PR 15 was frozen before other edits. The revised safety profile had two smoke launches. Both used clean scratch media, 2 vCPUs, 3072 MiB and no network. No RAM score is assigned to either. In R1, deliberate audit mutation triggered the safety stop and printed a Python traceback on collector exit. R2 emitted a controlled error and returned failure without the traceback. All 12 controls restored the baseline and cleared the durable marker. The audit fault remained injected throughout the affected trial. A Python 3.14 ResourceWarning in both guests came from an unclosed SQLite connection in the observer test. The fixture now explicitly closes it. The final WSL test suite covers that cleanup. [Control replay and release caveats](VM_VALIDATION.md)

## How to repeat

The [Linux job](../../.github/workflows/observer.yml) pins the inventory of modules and detector-install order. From a clean checkout with Linux Python 3.11+, x86-64 Rust and a C linker, run these commands under a regular user. Keep the locked actuator dependency cached for disconnected use.

```bash
cargo test --locked --offline
cargo build --release --locked --offline
install -m 755 target/release/deadlock gp1_demo/deadlock
python3 -B -m unittest discover -s tests -v
python3 -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched tools.vmware.test_ram_window tools.vmware.test_deadlines tools.vmware.test_tail tools.vmware.test_startup tools.test_defense_review
cargo test --locked --manifest-path actuator/Cargo.toml
cargo build --release --locked --manifest-path actuator/Cargo.toml
cargo fmt --all --check
cargo fmt --manifest-path actuator/Cargo.toml --check
python3 -B -m gp1_demo --samples 4 --interval 0.5
python3 -B -m gp1_demo.defense --seconds 16 --cycle
python3 -B -m gp1_demo.defense --seconds 16
```

## Independent checks

* [Runtime integration](../../tests/test_runtime.py) covers live collection, retention, identity, socket-free observation, read-only routing, freshness and genuine cooperating waits. [Handoff fixtures](../../tests/test_inference.py) exercise missing files, per-resource units, counter reset and identity reuse, cutoff, model mismatch, abstention and strictly timed mock replies.
* [Faults](../../tests/test_recovery.py) cover a storage cap rollback, committed reads during a writer transaction, missing or future stores, broken audit after repair, process-generation gaps, expired evidence, detector silence, malformed paths, and denial for memory, CPU and I/O. [Additional permit and authorization checks](../../tests/test_se_regressions.py) exercise time passing during audit and withdrawal after collection stops.
* [Actuator fixtures](../../actuator/src/tests.rs) use private regular files and socket pairs. The tests exercise peer and PID identity, startup journal collisions, external writer behavior, ownership, journal exhaustion, control aliasing and revoked permits. [Mutex graph cases](../../gp1_demo/deadlock.rs) include a finite 8,000-edge chain and a terminal two-thread cycle, a self-cycle, two independent cycles, a tail and malformed records.
* [HTTP fixtures](../../tests/test_dashboard.py) exercise dashboard and status, history, audit and capabilities. An unknown route gives 404. Incorrect Host and cross-site requests give 403. POST, PUT, DELETE, PATCH, TRACE, OPTIONS and HEAD have no implementation and return 501. DB snapshots before and after agree. The frontend receives no control API.
* [Browser automation](../../tools/check_dashboard_recovery.py) passed on Chrome 159.0.8154.113 using Playwright with a local HTTP fixture. It checks identity, stale sample and snapshot timing, quality, controls, tabs, HTTP 503, session history, recovery and narrow widths. Separate Linux integration verifies the real API.
* [Boot replay](../../tools/vmware/test_startup.py) verifies source markers, ordered releases, strict throughput gates and historical archives, recomputes every synthetic row and exercises malformed orders. The observed T miss count and restoration evidence are preserved in [the result](RAM_STARTUP_FINAL_RESULTS.md).

GP1 acceptance is limited to the isolated fixtures, unprivileged observer and delegated groups actually covered. Browser assistive-device testing, capacity limits under sustained load, installed service supervision, multi-user approval, SIGKILL while holding a live control and power-loss recovery are outside this executed set.


## Measured verification boundaries

The injection in the safety suite edits only a temporary audit row in a disposable VM. The six trials per boot combine CPU, memory and I/O with normal lease expiry and loss of approval due to that modification. They are distinct from the three trial workload boots. The first smoke transcript has three audit-fault collector exits with Python exceptions. The second consumed the same faults with structured collector shutdown. A serial permission error would invalidate the launch. No other safety results were substituted.

The final WSL check ran on Python 3.14.4 under a separate Linux directory. Cargo was 1.101.0 with the x86_64-unknown-linux-musl target. Windows Python 3.12.10 reported 15 application skips and six replay skips. Linux reran both groups with zero skips. No forecast fixtures use a real provider. The first unsuccessful root-only run is recorded above. Windows and WSL counts overlap across checks.

### Rebuild and test from a clean dependency cache

To prefill support crates during approved setup use `cargo fetch --locked --manifest-path actuator/Cargo.toml`. No extra Python packages are needed by application discovery. Install Playwright and Chrome only for the separate browser command. Enable the browser fixture with `python -B tools/check_dashboard_recovery.py --browser /path/to/chrome`. For CI use the linked workflow's inventory. The Ubuntu 24.04 hosting runner is a compatibility check. Target kernel trials are recorded separately.

For the three-arm offline score see [startup results](RAM_STARTUP_FINAL_RESULTS.md). Each block includes three scored arms. The forced recovery arm at the end of each boot has a separate fault deadline.


[Closeout implementation](https://github.com/Ammar-M-Eid/AIOS/commit/1613d5c961d01041a23c29e3c48ba6b77dbc79f5) | [PR 16](https://github.com/Ammar-M-Eid/AIOS/pull/16) | [Launch revision](https://github.com/Ammar-M-Eid/AIOS/commit/f28dadd062db6af69454a7c9e4f5d25d8e96100c)


The [first branch action](https://github.com/Ammar-M-Eid/AIOS/actions/runs/52402202332) completed successfully. An isolated offline replay requires all three scored openings. Two control-only launchers have separate test inventories. The revised workflow checks cargo fmt in each crate.
