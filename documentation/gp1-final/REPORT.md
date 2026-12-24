# AIOS GP1 project report

Draft for team review | CSE493 / AIE493 | 2026–2027

This report describes the proposed AIOS Linux user-space resource optimizer and the evidence available on 24 December 2026. The implementation evidence is a bounded read-only telemetry demonstration on Ubuntu 26.04.1 WSL2. Target Ubuntu 24.04 validation, model evaluation and controlled actuation remain open. The team must confirm the approved GP1 scope and review this draft against the original course form before submission.

## 1. Requirements listing and analysis

AIOS investigates whether resource-pressure signals and workload context can support timely, safe recommendations for CPU, memory and I/O. Linux exposes current pressure through PSI. Any improvement over an existing configured systemd response requires a matched evaluation. Local user demand has not been validated.

The requirement catalog and behavior specification contain the detailed functional and nonfunctional requirements. The collector must retain missing-data reasons, distinguish process instances and avoid collecting command lines or environment variables. The design separates observations, predictions, decisions and actions. The read-only dashboard cannot issue commands. The proposed control path requires independent resource checks, authorization, bounds, readback and recovery.

Prioritize trustworthy collection and provenance before model comparisons. Treat unsupported controls as recommendation-only. CPU weight, memory high and device-specific I/O limits have different semantics. The resource-control scope defines the proposed boundaries [1–3].

## 2. Solution design and diagrams

The C4 context and container views define the system boundary and proposed service responsibilities [4]. The data-model schemas describe separate telemetry/decision and audit stores [5]. Their field definitions and retention policy require owner and security review.

Figure: documentation/architecture/c4/01_c4_system_context.png | Figure 1. Proposed AIOS system context [4].

Figure: documentation/architecture/c4/02_c4_container_architecture.png | Figure 2. Proposed service boundaries [4].

The diagram describes the intended design. The running observer connects collection, storage, mutex analysis, health checks and a local dashboard. The control path in Figure 2 remains proposed. A model cannot write kernel controls. Before any future action, the actuator must revalidate identity, freshness, ownership, controller availability and resource-specific authorization. A watchdog must handle failed readback and guarded recovery.

## 3. Project planning

The existing Scrum plan provides a proposed schedule, risk register and capacity assumptions [6]. Its estimates require confirmation against actual team availability. Track dated planning decisions, individual contributions and review outcomes in the team board. Link evidence of equitable planning and timely delivery to actual artifacts.

The defense date is unconfirmed. Submit the report five days before the confirmed presentation date. Confirm whether the 30-minute allocation includes questions. The GP1 scope denominator and deliverable acceptance criteria require supervisor agreement. Remaining integration and controlled evaluation belong in the GP2 plan unless separately demonstrated.

## 4. Implementation approach

The read-only demo reuses a procfs collector. It samples host PSI, CPU counter deltas and the current process. The first CPU utilization value is unavailable until a second counter sample. Missing PSI remains null with a quality indication. The output is a sanitized summary.

The Linux observer samples per-core activity, memory, swap, fault and reclaim counters, device throughput and process resource use. SQLite holds bounded observations separately from the audit log. A periodic health check reports stale samples and integrity failures. The dashboard exposes local read-only views. The current health check shares the observer process. Independent failure recovery remains future work.

Rust checks the wait graph of a cooperating application. A directed edge from thread A to thread B means A blocks on an exclusive mutex owned by B. A closed path establishes circular wait under the blocking mutex contract. Missing, stale or contradictory evidence produces an unknown result. The detector has no visibility into uninstrumented locks. It never treats pressure as lock evidence.

Three Rust tests and ten Python tests passed on Ubuntu 26.04.1 WSL2. A six-second fixture deliberately created a two-thread circular wait inside its own process. All three sampled frames showed the cycle. The test also exercised the dashboard endpoints, write rejection, stale evidence handling and audit mutation detection [7]. AI integration remains deferred.

An earlier four-sample live run exposed CPU, memory and I/O PSI on WSL. The recorded output is in the project evidence directory [7]. This run establishes basic collection on that environment. It does not establish Ubuntu 24.04 compatibility, model accuracy, action safety or workload benefit.

AI model integration and evaluation are deferred. Prior conversion checks [8] concern representation precision and storage. No project model accuracy, forecasting performance or workload improvement is claimed.

## 5. Adopted software ethics

The design favors data minimization, informed host-owner authorization, safety and transparent reporting. The demo emits aggregate values and a readability flag for its own process. The underlying collector can read process identifiers; restrict raw outputs and retention to the approved environment. Do not publish identifiable telemetry.

Collecting full command lines could simplify diagnosis but expose secrets and personal information. The selected approach omits them and accepts reduced diagnostic detail. Unbounded automatic control could reduce response time but risks disrupting other workloads. The selected approach defaults to observation and requires independently reviewed controls, limits and recovery. Publish unsupported claims as open questions so reviewers can judge the evidence.

Retain source attribution and check licenses before reusing third-party code, datasets and figures. Obtain permission for private data and course materials. Review applicable institutional privacy and research requirements with the supervisor. No approval or interview is claimed in this draft.

## References

[1] AIOS requirement catalog and behavior specification, documentation/requirements/AIOS_Requirement_Catalog.csv and AIOS_Requirements_and_Behavior_Specification.md.

[2] Linux kernel documentation, Pressure Stall Information, https://docs.kernel.org/accounting/psi.html

[3] Linux kernel documentation, Control Group v2, https://docs.kernel.org/admin-guide/cgroup-v2.html ; AIOS resource scope, documentation/requirements/AIOS_Resource_Control_Scope.md.

[4] AIOS C4 architecture, documentation/architecture/c4/README.md.

[5] AIOS data model, documentation/data-model/README.md.

[6] AIOS estimates and Scrum plan, documentation/planning/AIOS_Software_Engineering_Estimates_Risks_Scrum_Plan.md.

[7] gp1_demo/README.md, tests/test_observer.py and documentation/gp1-final/WSL_DEMO_RESULT.json.

[8] Check Dataset Readiness conversation, user-provided context, 24 December 2026. Reported results only.
