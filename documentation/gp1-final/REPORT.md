# AIOS GP1 project report

Draft for team review | CSE493 / AIE493 | 2026–2027

This report describes the proposed AIOS Linux user-space resource optimizer and the evidence available on 27 December 2026. The service introduced in 23b6a4f runs a Linux collector, independent watchdog, dashboard and Rust mutex detector. The separate actuator passed six kernel control and rollback trials on Ubuntu 26.10. The demonstrated service consumes a versioned external proposal. The team reports local model work. This release covers the interface and keeps external inference disconnected. Real model compatibility remains unverified. The team must confirm the approved GP1 scope and review this draft against the original course form before submission.

## 1. Requirements listing and analysis

AIOS investigates whether resource-pressure signals and workload context can support timely, safe recommendations for CPU, memory and I/O. Linux exposes current pressure through PSI. Any improvement over an existing configured systemd response requires a matched evaluation. Local user demand has not been validated.

The requirement catalog and behavior specification contain the detailed functional and nonfunctional requirements. The collector must retain missing-data reasons, distinguish process instances and avoid collecting command lines or environment variables. The design separates observations, predictions, decisions and actions. The read-only dashboard cannot issue commands. The proposed control path requires independent resource checks, authorization, bounds, readback and recovery.

Prioritize trustworthy collection and provenance before model comparisons. Treat unsupported controls as recommendation-only. CPU weight, memory high and device-specific I/O limits have different semantics. The resource-control scope defines the proposed boundaries [1–3].

The following must-have requirements illustrate the acceptance method. Each case retains its earlier catalog status until the team approves the complete requirement.

    ID       Need and rationale                 Verified check and boundary
    1.1.4    Report missing PSI explicitly      Invalid and missing channels flagged
             so absence cannot appear as zero.  Host demo refuses incomplete PSI.
    2.2.1    Refuse invalid proposals           LEAVE and no actor submission
             before changing a target.          for malformed input in the fixture.

The external contract joins process ID with its start time. Each proposal needs the previous run and monotonic window, while the actor checks its own permit. The engineering audit record [16] maps the remaining acceptance gaps to tests.

## 2. Solution design and diagrams

The C4 context and container views define the system boundary and proposed service responsibilities [4]. The data-model schemas describe separate telemetry/decision and audit stores [5]. Their field definitions and retention policy require owner and security review.

Figure: documentation/architecture/c4/01_c4_system_context.png | Figure 1. Proposed AIOS system context [4].

Figure: documentation/architecture/c4/02_c4_container_architecture.png | Figure 2. Proposed service boundaries [4].

The diagram describes the intended design. The running observer connects collection, storage, mutex analysis, health checks and a local dashboard. The Rust lab adapter implements a restricted control path, disconnected from normal service startup. A model cannot write kernel controls. Before any future action, the actuator must revalidate identity, freshness, ownership, controller availability and resource-specific authorization. A watchdog must handle failed readback and guarded recovery.

Figure: documentation/gp1-final/AS_BUILT.png | Figure 3. Installed observer and independent isolated laboratory on the scored branch.

The collector writes samples. The watchdog independently verifies the audit chain and writes its own heartbeat into the shared samples database. The loopback server opens query-only database connections and reads capabilities from Linux. The Linux collector writes its run phase separately. Only a current, authorized lab run can ask the actuator for a temporary setting. The external proposal path works with a test document, and integration with a trained model remains open.

## 3. Project planning

The current Software Project Management Plan (SPMP.md) splits delivery into requirements, collection, diagnosis, operational safety and submission. Its release estimate is 4 to 8 person-days for review, guest qualification, regression checks, report reconciliation and rehearsal. This is a new planning range. The original 133 to 195 person-days [6] covered the whole product from inception.

The critical sequence is confirmation of scope and guest access, a clean build, two live scenarios, evidence review, then submission five days before the confirmed defense. The safety reviewer may withhold controller qualification without blocking a read-only demonstration. Team availability, individual contribution records and the defense date still require confirmation.

The following record uses committed milestones. The original schedule is a baseline. Delivery and integration are distinct checkpoints.

    Baseline work            Dated artifact             Disposition
    GP1-01 traceability      19 Nov   db1f886            Draft catalog and links
    GP1-02 service design    24 Dec   23b6a4f            Observer reached a working build
    GP2-01 optimization      27 Dec   181e2da            RAM qualification fell short

The proposal interface was exercised with a controlled fixture. Model readiness, course decisions and an agreed schedule variance still require team records. The peer miss keeps the release in observation mode.

## 4. Implementation approach

The read-only demo reuses a procfs collector. It samples host PSI, CPU counter deltas and the current process. The first CPU utilization value is unavailable until a second counter sample. Missing PSI remains null with a quality indication. The summary command omits identifiers. The full dashboard exposes process IDs and start times to local readers. Use an approved single-user guest.

The Linux service samples CPU activity, RAM, swap, reclaim and fault counters, disk throughput, process use and pressure stall time. The collector owns the observation database. Separate processes serve the dashboard and check freshness and audit integrity. The watchdog records health and can withdraw a lab permit. Normal service mode never issues one.

A cooperating application publishes a consistent graph of exclusive mutex waits. Each edge points from a waiting thread to the current lock owner. Rust follows ownership chains and reports closed paths. Invalid, stale or inconsistent evidence yields unknown. The method cannot see uninstrumented locks.

Figure: documentation/gp1-final/LIVE.png | Figure 4. Live observation of two threads waiting on each other in a bounded application.

In a 45-frame Linux session, 41 frames showed the same circular wait. In a separate 20-frame ordinary session, 16 showed no cycle and none reported a cycle. Both ended with unknown after publication stopped. Neither issued a control permit. These are repeated observations of two scenarios [7].

The earlier suite passed 24 Python tests and nine Rust tests. The WSL rehearsal on the defense branch added two passing collector inventory tests [12]. Six Rust cases exercised the disconnected resource adapter through files and sockets, including refusal to restore a changed target. The adapter supports CPU weight, memory high and I/O weight. The VMware run verified CPU and device weights from 100 to 150 and back, plus a memory.high threshold from max to 128 MiB and back. The normal lease was two seconds. Each resource also recovered early after a deliberate audit failure triggered watchdog revocation. See VM_VALIDATION.pdf and VM_RESULTS.json. The follow-up workload experiment tested delay and useful work under contention [13]. Independent confirmation and competing-writer recovery remain open.

One WSL run sampled the observer ten times over 9.718 seconds. It averaged 1.303% of one CPU and reached 27,896 KiB peak RSS [9]. This measurement excludes the browser, lock publisher and detector. The proposed overhead limits still require repeated paired trials on the intended guest.

The Linux documentation warns that I/O wait ticks may decrease [10]. Rising idle ticks can mask the decrease. The collector now rejects the affected interval and resumes on the next valid pair. A regression test verifies both outcomes.

We rechecked all six local trial hashes and CSV structures [12]. The CPU and I/O control and stall pairs contain 501 samples in four complete runs. Both memory runs were incomplete. We excluded their 66 samples. Each complete condition has only one run, so independent evaluation requires more captures. AI model integration and evaluation are deferred. Prior conversion checks [8] concern representation precision and storage. The measurements below concern system behavior only.

We repeated the pilot [13] with matching monitoring on three fresh Ubuntu 26.10 boots. We scheduled 9,720 comparison responses. A fixed CPU weight of 150 reduced median paired p95 by 18.26 percent and retained at least 87.57 percent of competing work. Fixed RAM and I/O settings failed the joint target. The primary observation windows showed no sustained slowdown. In a separate boot with larger memory requests the revised rule detected three of three slowdowns. The earlier rule detected one. Three leases reduced early p95 and increased full-window p95. Ten loaded audit faults across the four boots recovered. We retain observation as the service default [14].

The isolated Rust memory profile now checks the exact starting point of 64 MiB before applying a 160 MiB high boundary for a nominal six seconds. This covers the 4.5-second scheduled window. The default scheduler kept at least 80 percent of competing work in eight of nine pairs. We then enrolled the foreground and the competing worker on distinct virtual CPUs in both arms for a separate study [15].

With separate guest CPUs, full-window 95th percentile latency fell in 9/9 pairs. The median paired reduction was 95.56 percent. The competing worker kept at least 80 percent of its reference job count in 8/9 pairs. Its lowest ratio was 77.97 percent. This profile failed the screen. In the weakest block the worker completed 4,859 jobs compared with 6,232. One peer loss disqualifies this setting for wider use. Loaded audit faults restored the original value and cleared the outstanding journal in all six scored boots.

A third scheduling condition changed the guest launch to reduce competing scheduler and interrupt activity on virtual CPU 1 [17]. Both arms shared it. With guest CPU 1 reserved, median paired p95 fell 96.69 percent over all 90 responses. The competing worker retained at least 80 percent of its reference jobs in 9/9 pairs. Its worst result was 81.34 percent. The experiment passed the predeclared lab test. The admission rule triggered in 9/9 comparisons. The revised arm missed 235 of 810 deadlines compared with 777 in observation. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed. All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. Guest reservation needs a dedicated operator and matching hardware. This is an isolated feasibility test.

An independent review identified confusing proposal outcomes and old browser details during disconnection. The runtime now records a bounded rejection reason for each affected decision window, displays collection termination separately from evidence age and removes obsolete mutex details after a failed refresh. The Linux tests and browser checks appear in the review record [16].

A follow-up tested a worker that reuses a bounded mapping during an admitted lease [18]. B observed, D retained the previous controller and R added buffer reuse. The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. R retained at least 80 percent of B's background work in 9/9 blocks. Its minimum was 90.43 percent (7,287 of 8,058 copies). The median paired p95 change against B was -97.96 percent. The predeclared study passed. R applied in 8/9 blocks and D applied in 5/9. Every abstention counts. Boot 2 block 3 accounted for 61 misses after the pressure gate declined R. In block 1 of that guest, R received a lease and still missed 47. The 25 ms target starts at each scheduled arrival. Admission time precedes the burst.

All 18 CPU, memory and disk expiry and audit tests restored their original settings and cleared their journals. Three loaded RAM audit failures restored memory.high in 916.72 to 1019.09 ms from observed application. The observed permit-loss interval to restoration was 25.48 to 101.25 ms. Each guest also passed all nine actuator tests. The benefit depends on worker participation and guest processor enrollment.

The next RAM experiment examined the two earlier exceptions [19]. The original block 2.1 already had an active lease. Its 47 misses occurred with zero high events in the scored interval. Policy declined 2.3 after a single active miss. That case accounted for 61. The new gate accepts those prior inputs, with fresh authorization required on each guest. Elapsed and thread clocks now expose gaps between execution and response time.

The first candidate missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. The next candidate missed 174/810 with all peer floors intact. The two failed series have separate scores.

Both eight-request histories must record memory stalls and increments in the high counter. A single active miss now qualifies in the lab when both histories also reach 20 ms p95. A verified lease enables the foreground to use two 4 MiB work areas. One helper hashes the second of three 4 MiB reads. The peer writes the same data into a fixed-size view and verifies the 96 MiB destination after timing. The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80 percent of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09 percent and 124.12 percent. The predeclared comparison passed.

T admitted 9/9 windows. All nine T histories also qualified under the prior gate. The worst block was 3.1 with 6 misses. The median of nine full-burst p95 values was 15.033 ms for T and 23.789 ms for R. Across nine fresh Ubuntu 26.10 launches, all 54 CPU, RAM and disk checks and nine loaded RAM faults restored their controls. The longest loaded rollback was 1023.21 ms from application. Each guest passed 31 Python and nine Rust actuator tests. The fresh second guest recorded four and two misses in blocks 1 and 3. In guest 3, p95 still exceeded 25 ms in two bursts. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

### Measuring the first response [20]

The enrolled foreground reader uses one helper to hash the middle slot of each request. Two reusable 512 KiB buffers replace two 4 MiB buffers. Each original slot feeds eight sequential reads into a single digest. Each block still verifies 270 ordered 4 MiB hashes. The first request pays for construction and first touch. The last pays for shutdown. The uncapped background loop shares guest CPU 1 with the helper.

T missed 26 of 270 early deadlines and 26 of 810 overall. The previous worker R missed 21 early and 81 overall on the same boots. T completed at least 80% of the background jobs in 9/9 pairs against observation and 9/9 against R. Minimum retention reached 122.69% and 88.46% respectively. The registered comparison failed.

T met the first deadline in 7/9 blocks. Median first response was 15.401 ms versus 39.386 ms for R. Median initialization was 1.833 ms versus 19.169 ms. T missed 0 after the first 30. T received 9/9 leases. Median paired p95 change against B was -98.78% with boot medians of -98.78%, -99.13%, -98.58%. The median block p95 was 12.584 ms for T and 13.755 ms for R.

The rejected queue recorded 75 missed deadlines, including 49 during startup. The tiled reader still encountered startup jitter. The comparison includes construction, waiting and shutdown. The analysis discloses one amended thread CPU check. The original guest timestamps remain available for review.

## 5. Adopted software ethics

Following the ACM Code of Ethics principles on harm, honesty and privacy [11], the design favors data minimization, informed host-owner authorization, safety and transparent reporting. The demonstration uses an opt-in application, aliases lock identities and deletes temporary records on exit. The underlying collector can read process identifiers; restrict raw outputs and retention to the approved environment. Do not publish identifiable telemetry.

Collecting full command lines could simplify diagnosis but expose secrets and personal information. The selected approach omits them and accepts reduced diagnostic detail. Unbounded automatic control could reduce response time but risks disrupting other workloads. The selected approach defaults to observation and requires independently reviewed controls, limits and recovery. Publish unsupported claims as open questions so reviewers can judge the evidence.

Retain source attribution and check licenses before reusing third-party code, datasets and figures. Obtain permission for private data and course materials. Review applicable institutional privacy and research requirements with the supervisor. No approval or interview is claimed in this draft.

The research log records bibliographic evidence. The new source and rights register [16] lists review status for lab recordings, third-party code, distribution media and course materials. Raw snapshots and private university files stay local.

## References

[1] AIOS requirement catalog and behavior specification, documentation/requirements/AIOS_Requirement_Catalog.csv and AIOS_Requirements_and_Behavior_Specification.md.

[2] Linux kernel documentation, Pressure Stall Information, https://docs.kernel.org/accounting/psi.html

[3] Linux kernel documentation, Control Group v2, https://docs.kernel.org/admin-guide/cgroup-v2.html ; AIOS resource scope, documentation/requirements/AIOS_Resource_Control_Scope.md.

[4] AIOS C4 architecture, documentation/architecture/c4/README.md.

[5] AIOS data model, documentation/data-model/README.md.

[6] AIOS estimates and Scrum plan, documentation/planning/AIOS_Software_Engineering_Estimates_Risks_Scrum_Plan.md.

[7] AIOS build 23b6a4f, TEST_REPORT.md, TEST_OUTPUT.txt and OPERATIONS.md in documentation/gp1-final/.

[8] Check Dataset Readiness conversation, user-provided context, 24 December 2026. Reported results only.

[9] Observer measurement, documentation/gp1-final/MEASUREMENT.json and gp1_demo/measure.py.

[10] Linux kernel, procfs statistics, https://docs.kernel.org/filesystems/proc.html

[11] ACM Code of Ethics, sections 1.2, 1.3 and 1.6, https://www.acm.org/code-of-ethics

[12] AIOS collector inventory, DATA_EVIDENCE.md and tools/validate_inventory.py, 26 December 2026. Private archives retained locally.

[13] AIOS Ubuntu 26.10 paired workload study, research/WORKLOAD_RESULTS.md and research/workload/results.json, 26 December 2026.

[14] AIOS matched study and separate memory check, research/MATCHED_RESULTS.md and research/matched, 27 December 2026.

[15] AIOS full-window RAM comparison, research/RAM_WINDOW_RESULTS.md and research/RAM_PEER_RESULTS.md. Reproduce from research/ram-window.

[16] Review of revision 30e2cdb against the engineering branch, documentation/gp1-final/REVIEW_RESPONSE.md.

[17] Final lab placement study, research/RAM_RESERVED_RESULTS.md, three starts and 1,620 scheduled responses, nine randomized comparisons and three loaded failures.

[18] RAM deadline comparison, research/RAM_DEADLINES.md, research/ram-window/deadline and tools/vmware/deadlines.py, 27 December 2026.

[19] Reserved RAM service and peer trial, research/RAM_TAIL.md and tools/vmware/tail.py. The three launch profiles and scores appear under research/ram-window/tail, research/ram-window/direct and research/ram-window/split.

[20] Six Ubuntu 26.10 startup boots, research/RAM_STARTUP.md and research/ram-window/RAM-startup.pdf. Trace files and scores are under research/ram-window/startup and research/ram-window/tiles.
