# Software engineering hardening

## Current coverage at closeout

For current code use the [build report](SOFTWARE_ENGINEERING_TEST_REPORT.md), [requirements verification](SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv) and [operator procedure](SOFTWARE_ENGINEERING_RUNBOOK.md). The [paced cohort](RAM_STARTUP_FINAL_RESULTS.md) missed 12 of 810 deadlines. The split series retains 25 of 810 as its historical result. The earlier sections below remain tied to their respective revisions.


Base: b672d550ef4a05ee00bca5b5e1273634a6633bd3, draft PR #13 (ubuntu-ram-startup). PRs #10 through #13 merged in order into main at c57b3ae. The [Linux workflow](https://github.com/Ammar-M-Eid/AIOS/actions/runs/52346249528) passed on 07e9eb3. No research measurements, controller defaults, or AI work were changed.

## Defects and traceability

| Defect | Repair | Requirement / use case / story / sequence |
|---|---|---|
| The watchdog could retain a permit if the tick failed or renew a sample that expired during audit I/O. | Revoke on error or unhealthy status. Recheck freshness and collector state before publication. | 1.7.3, 1.7.4 / UC-12 / US-12 / SEQ-07 |
| An authorization could expire or be revoked after verification and before socket connection. | Validate source and heartbeat again after recording the lease request; record denial and do not connect. | 1.5.2 / UC-07 / US-06 / SEQ-03; 2.1.3 / UC-13, UC-18 / US-13 / SEQ-07 |
| Audit writes could create an empty file after audit deletion, or unpack a missing head. | Open audit for append in existing-only mode and reject missing head explicitly. | 1.7.2 / UC-13, UC-18 / US-13 / SEQ-07 |
| A negative SQLite window size could bypass the limit; invalid retention could discard nothing. | Reject nonpositive or noninteger retention and window bounds. | 1.3.1 / UC-04 / US-04 / SEQ-02 |
| A changed counter schema could raise KeyError, and unavailable status could overwrite a specific quality reason. | Reject mismatched counter keys and preserve existing quality reason. | 1.2.3, 1.2.4 / UC-03 / US-03 / SEQ-02 |
| The JSON parser accepted nonstandard constants. | Reject NaN and Infinity; retain duplicate-field rejection. | 1.2.2 / UC-03 / US-03 / SEQ-02; 1.4.1 / UC-05 / US-05 / SEQ-03 |

## Executed verification

- Windows, Python 3.12.7: `python -B -m unittest discover -s tests -p test_se_regressions.py -v` — ten passed, including a collector stop during heartbeat persistence and sample expiry in observer mode. Both cases check the final audit state.
- Offline suite: `python -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched tools.vmware.test_ram_window tools.vmware.test_deadlines tools.vmware.test_tail tools.vmware.test_startup tools.test_defense_review` — 61 collected, 55 passed, six skipped.
- `python -B -m compileall -q gp1_demo tests` and `git diff --check` passed.
- Local Graphify refresh and freshness checks passed using the bundled Python parsers. The generated index stays local.
- The Linux workflow on 07e9eb3 passed Python and Rust tests, release builds and both defense scenarios. The follow-up branch se-watchdog-state adds a second collector and age check after heartbeat persistence. A late transition updates both the heartbeat and the audit record. The default observer leaves permit files untouched.

## Remaining validation

The startup candidate missed 26 of 810 deadlines and failed its preset targets. Retain the split reader as the reference and preserve both unsuccessful cohorts. A fresh study should balance which worker starts first across boots and measure scheduling delay during the first 500 ms. No new guest control or stress run was performed for this change. Repeat expiry and forced recovery in an approved isolated guest before target qualification.
