# Independent review and software disposition

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../../research/RAM_TAIL.md) · [Three-page comparison](../../research/ram-window/RAM-tail.pdf) · [Timing summary](../../research/ram-window/split/summary.json) · [Rejected trial](../../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../../research/RAM_DEADLINES.md) · [One-page results](../../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../../research/ram-window/deadline/summary.json)


The private AIOS GP1 review evaluated main at 30e2cdb. We rechecked its claims on ubuntu-ram-window, which extends [the earlier study](https://github.com/Ammar-M-Eid/AIOS/pull/8). The candidate scope is a Linux observer and a bounded technical experiment. Reviewer estimates, team confirmations, approvals and integration claims require separate evidence.

## What a reviewer can verify

| Finding | Assessment and resulting action | Evidence and limits |
|---|---|---|
| G02 · candidate | The previous review combined main with separate experiment links. The engineering candidate packages each guest record, paired denominator and verification command on this branch. | [Frozen design](../../research/RAM_WINDOW_PLAN.md) and [all outcomes](../../research/ram-window/README.md). A merge and university release need their own decisions. |
| G05 · missing PSI | Confirmed. The interactive lock demo now requires all three PSI sources to parse, a regular account and the Rust executable. The read-only collector can represent a missing channel. | [Defense launcher](../../gp1_demo/defense.py) and [missing-data test](../../tools/test_defense_review.py). A successful doctor check indicates this machine's current capabilities. |
| SE-01 · rejected input | Confirmed. The collector exposes a specific input_reason and keeps the old input compatibility field. Invalid proposals leave each sampled target unchanged. An event with run, window, prior window and a controlled reason records each rejected evaluation. | [Runtime](../../gp1_demo/runtime.py), [review cases](../../tools/test_defense_review.py) and [valid then expired handoff](../../tests/test_handoff.py). The event count is the number of rejected sampling windows. These events store only allowlisted metadata. |
| SE-02 · stopped collector | Confirmed. A second health row keeps collector run and phase apart from the watchdog heartbeat. Clean exit and companion failure take precedence over a recent frame. Age still expires. A heartbeat from a previous run cannot authorize the next. | [Storage](../../gp1_demo/storage.py) and [Linux assertions](../../tools/test_defense_review.py). A hard crash can bypass the final phase write. Stale-data expiry still applies. |
| SE-03 · failed refresh | Confirmed in the handler. Unhealthy and failed reads now clear headlines, charts, data, log, enrollment details and pending views. Superseded fetches cannot repopulate a failed generation. | [Dashboard](../../gp1_demo/dashboard.html) and [Chrome reproduction](../../tools/check_dashboard_recovery.py). The test uses routed API fixtures so it can force all three HTTP failures deterministically. The Linux live test separately exercises the real loopback routes and Rust cycle fixture. |
| O03 · operational evidence | Denial now clears the lab permit on storage errors and emits a rate-limited reason without the original exception or database location. | [Audit mutation test](../../tests/test_runtime.py) checks successful issuance before changing a stored row, then denial and removal. [Watchdog test](../../tools/test_defense_review.py) simulates SQLite failure. A denied request cannot refresh the permit. |
| O04 · CLI and service | Corrected the service program name. Removed an unreachable permit mode and separated proposal reading from the collection loop. | [Service entry point](../../gp1_demo/service.py) and [workflow](../../.github/workflows/observer.yml). |

## Test conditions and release boundary

A local Ubuntu 24.04.1 LTS WSL2 session used the ordinary account nobody. Both finite 16-frame sessions completed. The positive case observed a cycle in 12 frames. The other returned no cycle in 12. Both expired stale evidence, verified the chain and left no permit. The ordinary Linux suite passed 31 checks. Separate evidence replay passed 26 checks and the review suite passed five. Three Rust detector checks and eight Rust actuator cases passed. The 31 guest cases and eight actuator tests in each RAM boot qualify the earlier guest bundle. Observer and browser fixes followed the guest runs.

Chrome 159.0.8154.113 exercised a rendered cycle followed by HTTP 503 on history, status and audit. Each failure cleared current evidence through all five tabs. Reconnection displayed the replacement verdict. The same check also exercised stale data, collector stop, missing heartbeat and numeric zero. No JavaScript errors occurred. A locally controlled browser with Playwright used the repository dashboard and intercepted endpoints. This is distinct from independent trial-device approval.

    python3 -B -m unittest discover -s tests
    python3 -B -m unittest tools.test_defense_review tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched tools.vmware.test_ram_window
    python3 -B -m gp1_demo.service doctor
    python3 -B -m gp1_demo.defense --seconds 16 --cycle
    python3 -B -m gp1_demo.defense --seconds 16
    python3 -B tools/check_dashboard_recovery.py --browser /path/to/chrome

[Target guest evidence](VM_VALIDATION.md) and the [full workload report](../../research/RAM_PEER_RESULTS.md) use Ubuntu 26.10. The compatibility runner has a different release. Audit recovery was tested in short isolated sessions. Observer-only overhead figures cannot be applied to the complete service.

## Defense trace from the requirements catalog

| Catalog item | Expected behavior | Measured result | Decision |
|---|---|---|---|
| 1.1.4 · pressure | Preserve missing or malformed PSI as a quality condition. Show valid zero. | test_pressure_preflight, test_deltas_and_malformed_pressure and Chrome zero-value check passed. | Verified for tested cases |
| 2.2.1 · safe denial | Invalid information must leave the target alone and prevent actor transport. | test_rejections_keep_reason_and_count recorded three separate denials, zero calls and a valid audit chain. The identity, bounds, control ownership and revocation cases are split across Linux and Rust tests. | Partial for the full catalog contract |
| 1.3.2 · bounded history | A reader cannot modify samples. Space and age need independent tests. | test_rolling_retention_and_read_only retains two of five samples. Journal space at the page cap still needs a separate trial. | Partial |
| Watchdog and readback | Revoke permits on broken audit and restore the guarded prior value before pending-state removal. | test_audit_mutation_blocks_permit and six loaded cases passed. [Journal evidence](../../research/ram-window/README.md). | Verified under injection |
| External model boundary | Match run, clock, process identity and value. Reject invalid evidence. | The handoff test recommends one controlled proposal and rejects its reuse. A genuine teammate model export is still pending. | Interface verified |
| Enrolled mutex cycle | Identify a genuine enrolled circular wait and expire old evidence. | test_live_cycle_and_dashboard and both short runs passed. A warning does not authorize termination. | Bounded extension |

The [catalog](../requirements/AIOS_Requirement_Catalog.csv), [traceability map](RUBRIC_TRACEABILITY.csv) and [rights register](SOURCE_RIGHTS.csv) carry different evidence. A test pass cannot supply a peer’s confirmation. The two CPU placement studies miss the 80% background floor once each. Ordinary mode stays read-only.

## Open items from the attached assessment

- Confirm personal contributions to GP1-01 and GP1-02 with dated artifacts, the alternative considered, the person who reviewed the change and the actual decision. Preserve the November plan. Leave missing attendance, role confirmation, change approvals and actual allocation blank.
- Verify the department’s approved scope, date and template and record the exact revision tested on the presentation device. Sign-off, final submission and external inference are team dependencies. Raw course forms remain private.
- A new locked [listener admission](../../actuator/src/endpoint.rs) accepts only an owned, single-link socket with a refused connection and a second matching identity. Nine Rust tests passed locally, including a live-listener refusal and clean restart. The isolated performance launches used the eight-test binary. Check any pending record manually before restarting. The lab exercise uses a new directory each time. Keep unresolved journals for operator review. No competing writer, power-cut, automatic restart recovery or indefinite audit-retention guarantee has been qualified.
- The review counted requirement rows and source files in an earlier revision. Preserve those counts with its date. This review selected directly testable risks and engineering gaps. The paper, slides and model work require their respective owners.

## Release artifacts

The [source and rights register](SOURCE_RIGHTS.csv) records the release decisions. The [engineering report](REPORT.pdf) embeds the current topology, must-have examples and dated milestones. Use [the software project plan](SPMP.pdf) to discuss acceptance with the team. Git revision 1c83550 pins the reviewed runtime, corrected UI and both scored RAM experiments. Rebuilds from the current checkout include those changes. Audit per-proposal rejection events count evaluation windows. The audit log continues to grow and integrity verification scans it. Measure capacity and set an approved retention policy before long-term deployment.

## Results after the independent software review

The last three Ubuntu 26.10 boots ran [2a60976](../../research/RAM_WINDOW_PLAN.md). Each guest launched the revised runtime, grant monitor and actor. Each passed all 31 ordinary guest Python and eight Rust cases. With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed. The activated foreground met 575 of 810 deadlines. The latency criterion compares paired p95 over the full window. The absolute 25 ms deadline remains an independent service target.

All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. The guest team inspected a separate lab launch for CPU reservation. The report's stale socket finding has an additional ninth local Rust test. Two further negative replay tests reject false reservation evidence or a false suite version. The [final checker](../../tools/vmware/test_ram_window.py) distinguishes guest fixtures from post-launch software revisions. Current local validation comprises 31 Linux observer tests, five review tests and 28 transcript checks. The original course approval and physical demonstration-device rehearsal stay with the owners.
