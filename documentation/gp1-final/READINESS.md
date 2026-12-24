# GP1 final readiness

Audit date 24 December 2026. Baseline `db1f886da04a5d4c9b763e31a5b8615e5461b3ac` on `gp1-final-readiness`. Working branch `gp1-evidence-readiness`. See [rubric traceability](RUBRIC_TRACEABILITY.csv) for individual criteria and template topics.

## Decision

Readiness is partial. The repository contains substantial design and planning evidence. A bounded read-only collection slice and its unit tests ran on Ubuntu 26.04 WSL2. The approved Ubuntu 24.04 host, final university template and forms, integrated prototype, labeled resource datasets, model results and team contributions remain unverified. No grade or 40–50% completion claim is made.

| Area | Status | Evidence | Limit |
|---|---|---|---|
| Planning, 10 | Partial | [Plan](../planning/AIOS_Software_Engineering_Estimates_Risks_Scrum_Plan.md) | Assumptions need team confirmation |
| Teamwork, 4 | Unverified | [Traceability](../requirements/Ammar_Requirements_Traceability.csv) | Dated contributions and collective decisions needed |
| Report, 6 | Partial | [Draft source](REPORT.md), [PDF](REPORT.pdf) | Team review and exact form alignment pending |
| Prototype and experiments, 10 | Partial | [Demo](../../gp1_demo/README.md), [data evidence](DATA_EVIDENCE.md) | WSL read-only only; no validated model or benefit |
| Presentation, 10 | Partial | [Storyboard and rehearsal](REHEARSAL.md) | Final template and live rehearsal pending |

Statuses describe the cited artifact or evidence, not awarded marks. VERIFIED in the traceability file means the named design source exists and was inspected; it does not establish implementation or academic acceptance. Owner roles are proposed and require confirmation.

## Scope and provenance

The proposed system is a Linux user-space optimizer for CPU, memory and I/O pressure. The [resource scope](../requirements/AIOS_Resource_Control_Scope.md) defines separate gates. Start in OBSERVE_ONLY. The demo reads procfs and produces a summary without changing controls. No stress workload or actuation was run.

The prompt cites historical collector tests and six archived trials. Those artifacts were not present on this branch. The local working tree contained a collector module, reused for the demo, but its original upstream revision was not established. The prior ChatGPT conversation is a report of conversion experiments; its underlying notebook and data were not available here. See [data evidence](DATA_EVIDENCE.md).

## Verification

On Windows Python 3.12.10 and Ubuntu 26.04.1 WSL2, `python -B -m unittest discover -s tests -v` passed 8 tests on each. On WSL, `python3 -B -m gp1_demo --samples 4 --interval 0.5` produced the [sanitized result](WSL_DEMO_RESULT.json). Kernel and capabilities appear in that file. The first CPU utilization sample is warmup. PSI values are historical averages. No workload effect or predictive performance follows from this run.

## Required decisions

Confirm the defense date, whether Q&A is inside the 30 minutes, the scope denominator for the expected 40–50%, team owners and availability. Submit the report PDF five days before the confirmed presentation date. Obtain the four private course files and authorized dataset/notebook revisions. Use the [backlog](GAP_BACKLOG.md) to close gaps.


Synthetic smoke checks exercised all 11 storage formats and the detection benchmark. These checks validate code paths only. They do not measure project data or model quality.
