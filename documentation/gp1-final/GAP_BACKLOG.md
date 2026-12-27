# GP1 gap backlog

The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../../research/MATCHED_RESULTS.md) and [reproducible evidence](../../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 contention study](../../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

Completed on 26 December 2026. Reviewed the four private course files and ran [six control trials](VM_VALIDATION.md) under Ubuntu 26.10.

Release 23b6a4f delivered two live Linux scenarios, watchdog and dashboard processes, a Rust lab adapter with isolated tests, a service runbook, an SPMP and test evidence. See [test results](TEST_REPORT.md). The P2 control gate below concerns actual host qualification. AI work is deferred by the project owner.

Owners are proposed roles pending team confirmation. Dates depend on the confirmed defense date D. Submit the report by D minus five days.

| Priority | Work | Dependency | Acceptance | Owner |
|---|---|---|---|---|
| P0 | Confirm scope, date and forms | Supervisor and team | Record approved scope denominator, date, form versions and Q&A allocation | Team lead |
| P0 | Inventory resource data | Owner access | Six hashes and CSV structures checked. Verify units, labels, owner permissions and independent runs | Resource owners |
| P0 | Validate target demo | Authorized Ubuntu 26.10 host | Read-only command passes; capture environment and sanitized output | Collector owner |
| Deferred | Evaluate resource models | Valid labels and grouped splits | Baseline and candidate evaluated on validation; reserve independent test and record cost | AI owners |
| P0 | Complete report | Final report form and evidence | Five sections in reviewed PDF and editable source; verify links and claims | Report owner |
| P0 | Review [private deck](SUBMISSION.md) | Team and device | Confirm roster, assigned notes and offline projector readability | Presentation owner |
| P0 | Establish contribution evidence | Team records | Dated issues, reviews and decisions mapped to actual members | Team lead |
| P1 | Rehearse and review ethics | Team availability | Timed run, question log, privacy/license review and offline demo fallback | Whole team |
| P2 | Qualify additional workloads and devices | Separate owner/security approval | Repeat under contention and interruption with independent benefit and recovery measurements | GP2 owners |

Review progress at each actual team meeting. Record decisions and blockers with dates. No live control is authorized by this backlog.

Completed the [bounded paired workload pilot](../../research/WORKLOAD_RESULTS.md). Further qualification requires larger independent traces, response timestamps at lease boundaries and independently instrumented restart and ownership tests. The delivery decision remains observation by default.
