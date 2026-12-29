# GP1 final readiness

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


**Ubuntu 26.10 RAM startup still missed 26 of 810 deadlines.** The smaller buffers cut median first response from 43.64 to 15.40 ms across the archived and fresh series. Seven of nine first requests met 25 ms. Early misses rose from 22 to 26. The two opening bursts on boots 2 and 3 accounted for 20 losses. All 540 later requests met their deadlines.

The candidate retained at least 88.46% of the previous worker's copies and 122.69% of observation in every pair. The median block p95 was 12.58 ms. The previous worker recorded 21 early and 81 total misses on the same three boots. The candidate failed both historical deadline targets and the paired early target. Keep the previous worker as the reference. The rejected general queue missed 75 deadlines on three separate boots.

[Boot-by-boot study](../../research/RAM_STARTUP.md) | [Results PDF](../../research/ram-window/RAM-startup.pdf) | [Recomputed counts](../../research/ram-window/tiles/summary.json)

**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../../research/RAM_TAIL.md) · [Three-page comparison](../../research/ram-window/RAM-tail.pdf) · [Timing summary](../../research/ram-window/split/summary.json) · [Rejected trial](../../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../../research/RAM_DEADLINES.md) · [One-page results](../../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../../research/ram-window/deadline/summary.json)


**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../../research/RAM_RESERVED_RESULTS.md) · [All job counts](../../research/ram-window/reserved/summary.json) · [Two-page review](../../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../../research/RAM_PEER_RESULTS.md) · [Default scheduler](../../research/RAM_WINDOW_RESULTS.md) · [Audit response](../../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../../research/MATCHED_RESULTS.md) and [reproducible evidence](../../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](../../research/WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

See [the submission checklist](SUBMISSION.md) for the private template, speaker timing and open approvals. The read-only WSL technical rehearsal reproduced both lock scenarios. The [collector review](DATA_EVIDENCE.md) verified six hashes and four complete trials.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [guest evidence](VM_VALIDATION.md).

## Service release 23b6a4f

The live defense launcher runs separate collector, watchdog and HTTP processes. Nine Rust and 24 Python tests passed locally. Two finite Linux runs demonstrated a real blocking cycle and ordinary locking. At that earlier milestone the actuator used files and sockets. Inference remains disconnected. See the operating guide, test report and SPMP in documentation/gp1-final. Use the service launcher for the defense. Earlier observer counts describe previous builds.


Audit date 24 December 2026. Baseline `db1f886da04a5d4c9b763e31a5b8615e5461b3ac` on `gp1-final-readiness`. Current defense branch `gp1-defense-evidence` from merge 7852836. See [rubric traceability](RUBRIC_TRACEABILITY.csv) for individual criteria and template topics.

## Earlier engineering review

At `bc5fd27`, 11 Linux Python tests passed, including recovery after decreasing I/O wait counters. Three Rust tests cover graph behavior. See the [defense guide](SOFTWARE_DEFENSE.md) for design choices and [cost measurement](MEASUREMENT.json) for the limited observer run. The following section records the earlier integration milestone.

## Software engineering update

The [Linux runbook](../../gp1_demo/README.md) covers the read-only runtime, resource units, Rust deadlock detector, SQLite storage, dashboard and test procedure. [Engineering coverage](ENGINEERING.csv) maps the complete requirements catalog and a proposed mutex extension. The integrated suite passed 10 Python tests and 3 Rust tests on WSL2. Three frames showed the deliberately induced two-thread wait cycle. At runtime revision `7dfaee0`, a separate 30-sample WSL run showed no cycle at sample 1, a cycle at samples 2–24 and unknown at samples 25–30 after publication stopped. The five navigation views opened in headless Edge. This extends the earlier eight-test baseline below. AI and privileged controls remain outside this build.

## Decision

Readiness is partial. The repository contains substantial design and planning evidence. A bounded read-only collection slice and its unit tests ran on Ubuntu 26.04 WSL2. The Ubuntu 26.10 lab verifies bounded control. Deployment on other machines, labeled resource datasets, model results and team contributions remain unverified. No grade or 40–50% completion claim is made.

| Area | Status | Evidence | Limit |
|---|---|---|---|
| Planning, 10 | Partial | [Current SPMP](SPMP.pdf) | Assumptions need team confirmation |
| Teamwork, 4 | Unverified | [Traceability](../requirements/Ammar_Requirements_Traceability.csv) | Dated contributions and collective decisions needed |
| Report, 6 | Partial | [Draft source](REPORT.md), [PDF](REPORT.pdf) | Team review and exact form alignment pending |
| Prototype and experiments, 10 | Partial | [Service test report](TEST_REPORT.pdf), [data evidence](DATA_EVIDENCE.md) | WSL observer and Ubuntu 26.10 control trials. No validated model or benefit |
| Presentation, 10 | Partial | [Storyboard and rehearsal](REHEARSAL.md) | [Private deck rendered and timed](SUBMISSION.md). Team rehearsal and device check pending |

Statuses describe the cited artifact or evidence, not awarded marks. VERIFIED in the traceability file means the named design source exists and was inspected; it does not establish implementation or academic acceptance. Owner roles are proposed and require confirmation.

## Scope and provenance

The proposed system is a Linux user-space optimizer for CPU, memory and I/O pressure. The [resource scope](../requirements/AIOS_Resource_Control_Scope.md) defines separate gates. Start in OBSERVE_ONLY. The demo reads procfs and produces a summary without changing controls. The read-only demo performs no actuation. The separate control experiment uses a sleeping workload.

A private collector inventory check verified all six archive hashes and four completed CPU and I/O runs. The two memory runs remain incomplete. The local working tree contained a collector module, reused for the demo, but its original upstream revision was not established. The prior ChatGPT conversation is a report of conversion experiments; its underlying notebook and data were not available here. See [data evidence](DATA_EVIDENCE.md).

## Earlier verification

On Windows Python 3.12.10 and Ubuntu 26.04.1 WSL2, `python -B -m unittest discover -s tests -v` passed 8 tests on each. On WSL, `python3 -B -m gp1_demo --samples 4 --interval 0.5` produced the [sanitized result](WSL_DEMO_RESULT.json). Kernel and capabilities appear in that file. The first CPU utilization sample is warmup. PSI values are historical averages. No workload effect or predictive performance follows from this run.

## Required decisions

Confirm the defense date, whether Q&A is inside the 30 minutes, the scope denominator for the expected 40–50%, team owners and availability. Submit the report PDF five days before the confirmed presentation date. The four private course files were reviewed on 26 December. The report has five sections and is due five days before the confirmed presentation. Both evaluation forms use 40 marks. Keep the forms and 22-slide template private. Obtain authorized dataset and notebook revisions. Use the [backlog](GAP_BACKLOG.md) to close gaps.


Synthetic smoke checks exercised all 11 storage formats and the detection benchmark. These checks validate code paths only. They do not measure project data or model quality.
