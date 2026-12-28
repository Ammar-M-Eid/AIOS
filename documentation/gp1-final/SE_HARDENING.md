# Software engineering hardening

Base: b672d550ef4a05ee00bca5b5e1273634a6633bd3, draft PR #13 (ubuntu-ram-startup). Existing PRs #10–#13 were open, mergeable, and their preceding Linux observer runs succeeded. No research measurements, controller defaults, or AI work were changed.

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

- Windows, Python 3.12.7: `python -B -m unittest discover -s tests -p test_se_regressions.py -v` — eight passed.
- Offline suite: `python -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched tools.vmware.test_ram_window tools.vmware.test_deadlines tools.vmware.test_tail tools.vmware.test_startup tools.test_defense_review` — 61 collected, 55 passed, six skipped.
- `python -B -m compileall -q gp1_demo tests` and `git diff --check` passed.
- Graphify freshness check reported a missing/stale index. The sandbox cannot stage the existing repository index; refresh and check after syncing the commit.
- This is not live Linux, Rust or VM evidence. WSL is unavailable in this execution environment. CI must rerun; retain the previous observer-only default. The actuator independently checks permit and request age. No live resource changes were attempted.

## Pending acceptance

Review the stacked drafts in order. Keep the archived failed RAM candidates; the startup candidate did not meet its deadline targets. Run existing Linux integration and Rust tests and repeat controlled expiry/forced recovery in an approved isolated guest before qualification. Do not infer production readiness from historical guest trials or these fixture checks.
