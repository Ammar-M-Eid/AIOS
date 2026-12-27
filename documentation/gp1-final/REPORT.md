# AIOS GP1 project report

Draft for team review | CSE493 / AIE493 | 2026–2027

This report describes the proposed AIOS Linux user-space resource optimizer and the evidence available on 27 December 2026. The service introduced in 23b6a4f runs a Linux collector, independent watchdog, dashboard and Rust mutex detector. The separate actuator passed six kernel control and rollback trials on Ubuntu 26.10. Models remain deferred. The team must confirm the approved GP1 scope and review this draft against the original course form before submission.

## 1. Requirements listing and analysis

AIOS investigates whether resource-pressure signals and workload context can support timely, safe recommendations for CPU, memory and I/O. Linux exposes current pressure through PSI. Any improvement over an existing configured systemd response requires a matched evaluation. Local user demand has not been validated.

The requirement catalog and behavior specification contain the detailed functional and nonfunctional requirements. The collector must retain missing-data reasons, distinguish process instances and avoid collecting command lines or environment variables. The design separates observations, predictions, decisions and actions. The read-only dashboard cannot issue commands. The proposed control path requires independent resource checks, authorization, bounds, readback and recovery.

Prioritize trustworthy collection and provenance before model comparisons. Treat unsupported controls as recommendation-only. CPU weight, memory high and device-specific I/O limits have different semantics. The resource-control scope defines the proposed boundaries [1–3].

## 2. Solution design and diagrams

The C4 context and container views define the system boundary and proposed service responsibilities [4]. The data-model schemas describe separate telemetry/decision and audit stores [5]. Their field definitions and retention policy require owner and security review.

Figure: documentation/architecture/c4/01_c4_system_context.png | Figure 1. Proposed AIOS system context [4].

Figure: documentation/architecture/c4/02_c4_container_architecture.png | Figure 2. Proposed service boundaries [4].

The diagram describes the intended design. The running observer connects collection, storage, mutex analysis, health checks and a local dashboard. The Rust lab adapter implements a restricted control path, disconnected from normal service startup. A model cannot write kernel controls. Before any future action, the actuator must revalidate identity, freshness, ownership, controller availability and resource-specific authorization. A watchdog must handle failed readback and guarded recovery.

## 3. Project planning

The current Software Project Management Plan (SPMP.md) splits delivery into requirements, collection, diagnosis, operational safety and submission. Its release estimate is 4 to 8 person-days for review, guest qualification, regression checks, report reconciliation and rehearsal. This is a new planning range. The original 133 to 195 person-days [6] covered the whole product from inception.

The critical sequence is confirmation of scope and guest access, a clean build, two live scenarios, evidence review, then submission five days before the confirmed defense. The safety reviewer may withhold controller qualification without blocking a read-only demonstration. Team availability, individual contribution records and the defense date still require confirmation.

## 4. Implementation approach

The read-only demo reuses a procfs collector. It samples host PSI, CPU counter deltas and the current process. The first CPU utilization value is unavailable until a second counter sample. Missing PSI remains null with a quality indication. The summary command omits identifiers. The full dashboard exposes process IDs and start times to local readers. Use an approved single-user guest.

The Linux service samples CPU activity, RAM, swap, reclaim and fault counters, disk throughput, process use and pressure stall time. The collector owns the observation database. Separate processes serve the dashboard and check freshness and audit integrity. The watchdog records health and can withdraw a lab permit. Normal service mode never issues one.

A cooperating application publishes a consistent graph of exclusive mutex waits. Each edge points from a waiting thread to the current lock owner. Rust follows ownership chains and reports closed paths. Invalid, stale or inconsistent evidence yields unknown. The method cannot see uninstrumented locks.

Figure: documentation/gp1-final/LIVE.png | Figure 3. Live observation of two threads waiting on each other in a bounded application.

In a 45-frame Linux session, 41 frames showed the same circular wait. In a separate 20-frame ordinary session, 16 showed no cycle and none reported a cycle. Both ended with unknown after publication stopped. Neither issued a control permit. These are repeated observations of two scenarios [7].

The earlier suite passed 24 Python tests and nine Rust tests. The WSL rehearsal on the defense branch added two passing collector inventory tests [12]. Six Rust cases exercised the disconnected resource adapter through files and sockets, including refusal to restore a changed target. The adapter supports CPU weight, memory high and I/O weight. The VMware run verified CPU and device weights from 100 to 150 and back, plus a memory.high threshold from max to 128 MiB and back. The normal lease was two seconds. Each resource also recovered early after a deliberate audit failure triggered watchdog revocation. See VM_VALIDATION.pdf and VM_RESULTS.json. The follow-up workload experiment tested delay and useful work under contention [13]. Independent confirmation and competing-writer recovery remain open.

One WSL run sampled the observer ten times over 9.718 seconds. It averaged 1.303% of one CPU and reached 27,896 KiB peak RSS [9]. This measurement excludes the browser, lock publisher and detector. The proposed overhead limits still require repeated paired trials on the intended guest.

The Linux documentation warns that I/O wait ticks may decrease [10]. Rising idle ticks can mask the decrease. The collector now rejects the affected interval and resumes on the next valid pair. A regression test verifies both outcomes.

We rechecked all six local trial hashes and CSV structures [12]. The CPU and I/O control and stall pairs contain 501 samples in four complete runs. Both memory runs were incomplete. We excluded their 66 samples. Each complete condition has only one run, so independent evaluation requires more captures. AI model integration and evaluation are deferred. Prior conversion checks [8] concern representation precision and storage. The measurements below concern system behavior only.

We repeated the pilot [13] with matching monitoring on three fresh Ubuntu 26.10 boots. We scheduled 9,720 comparison responses. A fixed CPU weight of 150 reduced median paired p95 by 18.26 percent and retained at least 87.57 percent of competing work. Fixed RAM and I/O settings failed the joint target. The primary observation windows showed no sustained slowdown. In a separate boot with larger memory requests the revised rule detected three of three slowdowns. The earlier rule detected one. Three leases reduced early p95 and increased full-window p95. Ten loaded audit faults across the four boots recovered. We retain observation as the service default [14].

## 5. Adopted software ethics

Following the ACM Code of Ethics principles on harm, honesty and privacy [11], the design favors data minimization, informed host-owner authorization, safety and transparent reporting. The demonstration uses an opt-in application, aliases lock identities and deletes temporary records on exit. The underlying collector can read process identifiers; restrict raw outputs and retention to the approved environment. Do not publish identifiable telemetry.

Collecting full command lines could simplify diagnosis but expose secrets and personal information. The selected approach omits them and accepts reduced diagnostic detail. Unbounded automatic control could reduce response time but risks disrupting other workloads. The selected approach defaults to observation and requires independently reviewed controls, limits and recovery. Publish unsupported claims as open questions so reviewers can judge the evidence.

Retain source attribution and check licenses before reusing third-party code, datasets and figures. Obtain permission for private data and course materials. Review applicable institutional privacy and research requirements with the supervisor. No approval or interview is claimed in this draft.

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
