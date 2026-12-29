# GP1 gap backlog

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../../research/RAM_TAIL.md) · [Three-page comparison](../../research/ram-window/RAM-tail.pdf) · [Timing summary](../../research/ram-window/split/summary.json) · [Rejected trial](../../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../../research/RAM_DEADLINES.md) · [One-page results](../../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../../research/ram-window/deadline/summary.json)


**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../../research/RAM_RESERVED_RESULTS.md) · [All job counts](../../research/ram-window/reserved/summary.json) · [Two-page review](../../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../../research/RAM_PEER_RESULTS.md) · [Default scheduler](../../research/RAM_WINDOW_RESULTS.md) · [Audit response](../../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../../research/MATCHED_RESULTS.md) and [reproducible evidence](../../research/matched/README.md).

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

## RAM lease follow-up

The [qualification run](../../research/RAM_WINDOW_PLAN.md) covers foreground and peer timing, healthy expiry and a loaded audit fault. Review a different working set, a cold restart during a lease and a competing writer on an independent host before any wider action. Include deadline misses, peer job counts and memory headroom.

## Deadline gate follow-up

Boot 2 block 3 accounted for 61 misses after the pressure gate declined R. In block 1 of that guest, R received a lease and still missed 47. The 25 ms target starts at each scheduled arrival. Admission time precedes the burst. Evaluate an independent host and nonzero content. Preserve safety checks, record early counters and queue delay separately, and compare eligibility without admitting a write from a lone slow sample.

## Remaining tail risk

T admitted 9/9 windows. All nine T histories also qualified under the prior gate. The worst block was 3.1 with 6 misses. The median of nine full-burst p95 values was 15.033 ms for T and 23.789 ms for R. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only. Test with uneven content, an independent host scheduler, and a peer without local cooperation. Quantify how often the near-budget rule acts on bursts that would recover naturally.
