# Engineering change history

| Base or change | Effect | Evidence |
|---|---|---|
| gp1-action-trace after PR 25 | Verify 1.7.1 in the installed guest. Record denied submissions and link the privileged actor to one admitted incident through exact readback and two-account review. | [Live trial](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-cross-service-action-audit) |
| gp1-incident-anchor after PR 24 | Link observer incidents and lab requests. Require a separate signed head in the installed witness profile. Exercise outage, rollback and reviewed restoration. | [Four boots](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-incident-and-checkpoint) |
| gp1-audit-role after PR 23 | Remove installed collector access to the journal, block unauthorized submissions and exercise verified reopening on a fresh installed guest. | [Audit evidence](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-audit-writer) |
| gp1-dashboard-role after PR 22 | Separate the installed HTTP identity. Use one bounded projection and enforce the earliest health deadline on all API reads. | [Dashboard tests](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-dashboard-isolation) |
| gp1-watch-roles after PR 21 | Separate installed credentials, isolate the health report and exercise independent recovery across two installed boots. | [Watchdog evidence](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-watchdog-separation) |
| gp1-installed-policy after PR 20 | Check CPU delegation under four accounts in installed Ubuntu. Use one mount for approval withdrawal and preserve the prior journal. | [Installed policy](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-policy-and-withdrawal) |
| gp1-policy after PR 19 | Pin a persistent CPU profile, reject unsafe enrollment and recheck approval during a lease. Exercise unrelated Unix callers and verify rollback. | [Policy and authorization](SOFTWARE_ENGINEERING_TEST_REPORT.md#persistent-policy-and-local-authorization) |
| gp1-installed after PR 18 | Require the state mount. Exercise four persistent OS boots with one unavailable device. Add explicit two-UID incident review, guarded restoration, prior confirmation and permanent enrollment retirement. | [Boot](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-startup) and [reconciliation](SOFTWARE_ENGINEERING_TEST_REPORT.md#operator-reconciliation) |
| gp1-persistence after PR 17 | Persist state on one blank guest disk across three boots. Rehearse a hard cut with hot SQLite state and an unresolved CPU lease. Require ordered replay evidence and exercise a full actor journal before and after admission. | [Three-boot report](SOFTWARE_ENGINEERING_TEST_REPORT.md#persistent-recovery) |
| gp1-lifecycle after PR 16 | Bind each lab permit renewal to the collector lock and run ID. Recognize full stores with exit 75. Limit repeat starts. Exercise real lifecycle failures in fresh live guests. | [Trial details](SOFTWARE_ENGINEERING_TEST_REPORT.md#lifecycle) |
| Main through [14](https://github.com/Ammar-M-Eid/AIOS/pull/14) | Earlier split, rejected queue and tile experiments and collector heartbeat repair. | [Hardening](SE_HARDENING.md) |
| [15](https://github.com/Ammar-M-Eid/AIOS/pull/15) | Optional peer pauses in the qualified guest profile. The scored source was `f28dadd062db6af69454a7c9e4f5d25d8e96100c`. The ordinary runtime has no pacing worker. | [Registered comparison](RAM_STARTUP_FINAL_RESULTS.md) |
| Merged base `5d7812d23396f2237125b561ff95def5cdb0343f` | Adopted balanced study, preserved all historical arms and archived zero-pause references. | [Three transcripts](../../research/ram-window/paced/summary.json) |
| Evidence closeout | Replay checks an exact foreground wait bound, timing, first releases, retained bytes, recovery, checksums and source-specific test totals. File evidence preserves failures. | [Replay regression](../../tools/vmware/test_startup.py) |
| Observer services | PSI quality, clock gaps, process churn, malformed input, prototype replies, freshness across collector and watchdog expiry, bounded SQLite pages, version validation and transactional rollback. | [Regressions](../../tests/test_recovery.py), [forecast interface](AI_INTEGRATION_CONTRACT.md) |
| Independent watchdog | Audit damage latches across restart and removes permit. The failed collector records its phase and exits cleanly with failure on lockout. | [Two safety runs](CLOSEOUT_CONTROLS.json) |
| Rust enrollment and recovery | Reject protected, non-leaf and wrong-UID targets. Tighten ownership before applying and restoring. Leave uncertain writes for review. | [Actuator cases](../../actuator/src/tests.rs) |
| Cooperative detection | Reject repeated waiters, validate detector paths against submitted edges and exercise long chains. | [Detector](../../gp1_demo/deadlock.rs) |
| Dashboard | Stale data, heartbeat, diagnosis and read failure have separate deadlines. Restricted GET routes keep the dashboard read-only. | [Browser checks](../../tools/check_dashboard_recovery.py) |
| Release process | Added hosted Rust formatting checks, independent offline evidence tests, private local index and one editable forecast message diagram. | [Test report](SOFTWARE_ENGINEERING_TEST_REPORT.md) |

For exact per-file history run `git log --oneline --first-parent` and `git diff --stat 5d7812d23 HEAD`. The original RAM admission, request count, deadline, checksums and integer floors stayed in the scorer. Original cohort records are retained verbatim. The RAM baseline remains reproducible from the archived split worker.


## Evidence lineage

The latest control verification used two purpose-built launchers built after PR 15. The paced evidence remains frozen at f28dadd062db6af69454a7c9e4f5d25d8e96100c. Each of the two new GP1 smoke launches was excluded from RAM admission and contributes no efficacy observation. Command-level reproduction is in the test report. GP1 retains the older laboratory profiles in the offline checker.


**Current branch.** [1613d5c9](https://github.com/Ammar-M-Eid/AIOS/commit/1613d5c961d01041a23c29e3c48ba6b77dbc79f5) was pushed to [PR 16](https://github.com/Ammar-M-Eid/AIOS/pull/16). The merge base is 5d7812d23396f2237125b561ff95def5cdb0343f. The Linux runner tested the functional changes. The score launcher was pinned at f28dadd062db6af69454a7c9e4f5d25d8e96100c.

## Compatibility and deadlines

Lab telemetry version 1 gains optional interval and quality metadata. Existing stores open only after checking their pair, schema version and complete local hash chain. Current scope includes three CPU, memory and I/O policies. One policy UID and one lab actor UID serve one enrolled workload at a time. A GP1 collector can run without any external data or workload. The actor reports a temporary change only after complete write and readback. If classification cannot prove the commit, the journal remains pending.
