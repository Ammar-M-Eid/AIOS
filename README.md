# AIOS

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.

[AI boundary](documentation/gp1-final/AI_INTEGRATION_CONTRACT.md)  |  [Trace matrix](documentation/gp1-final/SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv)  |  [Test ledger](documentation/gp1-final/SOFTWARE_ENGINEERING_TEST_REPORT.md)  |  [Revision history](documentation/gp1-final/SOFTWARE_ENGINEERING_CHANGELOG.md)  |  [Defense guide](documentation/gp1-final/SOFTWARE_ENGINEERING_DEFENSE_GUIDE.md)



**Ubuntu 26.10 RAM startup still missed 26 of 810 deadlines.** The smaller buffers cut median first response from 43.64 to 15.40 ms across the archived and fresh series. Seven of nine first requests met 25 ms. Early misses rose from 22 to 26. The two opening bursts on boots 2 and 3 accounted for 20 losses. All 540 later requests met their deadlines.

The candidate retained at least 88.46% of the previous worker's copies and 122.69% of observation in every pair. The median block p95 was 12.58 ms. The previous worker recorded 21 early and 81 total misses on the same three boots. The candidate failed both historical deadline targets and the paired early target. Keep the previous worker as the reference. The rejected general queue missed 75 deadlines on three separate boots.

[Boot-by-boot study](research/RAM_STARTUP.md) | [Results PDF](research/ram-window/RAM-startup.pdf) | [Recomputed counts](research/ram-window/tiles/summary.json)

**RAM deadlines fell from 120 to 25 misses in 810 scheduled responses.** The final three fresh Ubuntu 26.10 boots retained at least 80% of completed background work in every matched comparison. The lowest share was 128.09% against observation and 124.12% against the previous controller. The latter missed 226 in these same blocks.

This lab profile needs two cooperating applications. One foreground helper shares the peer's guest CPU. The peer writes into a fixed buffer through a writable view. All three arms verified every byte of the 96 MiB destination after timing. The ordinary service stays read-only.

[All 27 blocks](research/RAM_TAIL.md) ط¢ |  [Three-page comparison](research/ram-window/RAM-tail.pdf) ط¢ |  [Timing summary](research/ram-window/split/summary.json) ط¢ |  [Rejected trial](research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](research/RAM_DEADLINES.md) ط¢ |  [One-page results](research/ram-window/deadline/RAM-deadlines.pdf) ط¢ |  [Replay data](research/ram-window/deadline/summary.json)

[Software review and verification](documentation/gp1-final/REVIEW_RESPONSE.md) ط¢ |  [Engineering report](documentation/gp1-final/REPORT.pdf) ط¢ |  [Read-only launcher](gp1_demo/README.md)

**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](research/RAM_RESERVED_RESULTS.md) ط¢ |  [All job counts](research/ram-window/reserved/summary.json) ط¢ |  [Two-page review](research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](research/ram-window/peer/RAM-window.pdf) ط¢ |  [All nine guest CPU pairs](research/RAM_PEER_RESULTS.md) ط¢ |  [Default scheduler](research/RAM_WINDOW_RESULTS.md) ط¢ |  [Audit response](documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Two-page PDF](research/matched/Ubuntu-26.10.pdf), [matched results](research/MATCHED_RESULTS.md) and [reproducible evidence](research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](research/WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

[Research results and software review](research/README.md) compare archived pressure trials, the Rust detector and isolated rollback with published work.

[GP1 submission checklist and presentation timings](documentation/gp1-final/SUBMISSION.md) include the final-template rehearsal plan and links to the five-section report, test evidence and read-only demo.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred.

[Guest results](documentation/gp1-final/VM_VALIDATION.pdf) | [Measured values](documentation/gp1-final/VM_RESULTS.json) | [Repeat the test](tools/vmware/README.md) | [Resume work](prompts/RESUME.md)

## Run the live service

After the [Linux build](documentation/gp1-final/OPERATIONS.md), launch `python3 -B -m gp1_demo.defense --cycle` or `./tools/defense.ps1 -Cycle` on Windows with Ubuntu WSL. Open http://127.0.0.1:8765. Repeat without the cycle switch for the negative case.

[SPMP](documentation/gp1-final/SPMP.pdf) ط¢ |  [Test report](documentation/gp1-final/TEST_REPORT.pdf) ط¢ |  [Operations](documentation/gp1-final/OPERATIONS.pdf) ط¢ |  [Live capture](documentation/gp1-final/LIVE.png)

[Software engineering defense, architecture and measured costs](documentation/gp1-final/SOFTWARE_DEFENSE.md)

Linux observation and cooperative deadlock detection run independently of AI. Start with the [build, dashboard and bounded demo](gp1_demo/README.md). The [software engineering coverage matrix](documentation/gp1-final/ENGINEERING.csv) maps each catalog entry to its current scope.

- [Readiness audit](documentation/gp1-final/READINESS.md)
- [Gap backlog](documentation/gp1-final/GAP_BACKLOG.md)
- [Report draft](documentation/gp1-final/REPORT.pdf) and [editable source](documentation/gp1-final/REPORT.md)
- [Rehearsal and slide storyboard](documentation/gp1-final/REHEARSAL.md)
- [Read-only demo](gp1_demo/README.md)
- [Dataset evidence and benchmark commands](documentation/gp1-final/DATA_EVIDENCE.md)
- [Project context](ai-context/STATUS.md) and [agent instructions](AGENTS.md)

The private final template and evaluation forms have been reviewed. The final deck and team sign-off remain open. The report is a draft for team review.
