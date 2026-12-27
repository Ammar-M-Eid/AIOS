# Software engineering review

**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](MATCHED_RESULTS.md) and [reproducible evidence](matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

Reviewed the defense baseline and the changes on research-evaluation. This is a code and experiment review. It covers the read-only observer, Rust detector, private inventory and isolated actuator. The [reading list](SOURCES.md) includes four engineering books. Findings below identify the behavior checked and the evidence still required.

## Corrections made in this branch

| Finding and severity | Reproduction | Correction and verification |
|---|---|---|
| High for lab admission. A fresh permit with a third field passed the actuator check. | A temporary fixture wrote the correct run and timestamp followed by an extra token. Admission succeeded on the previous parser. | [Rust admission](../actuator/src/main.rs) now requires exactly two whitespace-delimited fields. [The regression](../actuator/src/tests.rs) failed before the fix and all seven cases passed after it. An extra token makes the file malformed. The protocol uses permit removal for revocation. |
| High for evidence integrity. A missing trial file could pass hash validation. | The validator compared a missing digest and a JSON null. Both became Python None. The new case returned true before the fix. | [Inventory validation](../tools/validate_inventory.py) requires a file digest before equality. [Four inventory tests](../tests/test_inventory.py) cover absence, tampering, time order and paths. |
| Medium for measurement. Previously waited-for child CPU time entered the numerator. | [The old measurement](../documentation/gp1-final/MEASUREMENT.json) ran in a fresh process. Reuse in a harness could count unrelated completed children [16]. | [Measurement helper](../gp1_demo/measure.py) subtracts the previous user and system values. [Five fresh processes](observer.json) isolate the peak RSS high-water mark, which cannot be subtracted. Run these serially. The fixed port must be free. |

The regression cases use observable interfaces, following chapter 12 of *Software Engineering at Google* [12]. The Rust fixture uses ordinary temporary files. The historical VM evidence applies to the fixture at f778523. The stricter parser has local and CI test coverage. The Ubuntu 26.10 workload boot now includes the malformed permit regression and all seven Rust tests passed.

## Review by design principle

| Principle | Evidence in the repository | Remaining decision or verification |
|---|---|---|
| Separate utilization from saturation. Gregg, *Systems Performance*, chapter 2 [9] | [Collector](../gp1_demo/telemetry.py) preserves PSI, counters, warmup and quality flags. The [CPU experiment](COMPARISON.md) shows why busy time alone can be ambiguous. | Keep counter deltas beside smoothed readings. Add work completed and failure counts to the evaluation harness. |
| Prevent circular waits. *Operating Systems, Three Easy Pieces*, chapter 32 [10] | [Mutex registry](../gp1_demo/diagnostics.py) snapshots exclusive waits under one condition lock. [Rust](../gp1_demo/deadlock.rs) checks conflicting evidence and follows wait chains. | Prefer a fixed acquisition order in team code. Keep the inverted pair confined to the bounded demo. Check stale evidence and missing publishers alongside the graph oracle. |
| Monitor symptoms and saturation. *Site Reliability Engineering*, chapter 6 [11] | The [watchdog](../gp1_demo/runtime.py) checks freshness and the audit chain. The trial harness records restoration. | Record completed work, errors, throughput and request latency per run. Track missed sample deadlines and age at the point of decision. |
| Least privilege and complete mediation [13] | [Actuator](../actuator/src/main.rs) checks the peer UID, target identity, lease freshness and value range. The guest delegates a selected file to a separate account. | A second writer could intervene between readback and restore. Use exclusive delegation and test concurrent modifications before wider use. Treat lost ownership as a reason for review. |
| Durability across failures [14,15] | The actuator syncs the pending file and its parent before changing the setting. It removes the journal after verified restoration. [Storage](../gp1_demo/storage.py) has separate SQLite transactions. | An abrupt exit can leave a live kernel setting and pending journal. The next startup rejects unresolved state. A reviewer needs an independent recovery path. A hash chain stored beside its head detects inconsistency, with limited protection against wholesale replacement. |

## Audit verification cost

The watchdog sleeps one second between checks. The actuator treats permits at least three seconds old as stale. The verifier reads the chain from its first event on every invocation. A delay therefore consumes freshness margin. Replacing verification with a last-row check would miss the early-row corruption exercised in the VM.

| Synthetic events | Median verification time in WSL2 |
|---:|---:|
| 100 | 0.148 ms |
| 1,000 | 1.032 ms |
| 10,000 | 10.222 ms |

[Method](audit.py) and [output](audit.json). Run `python3 -B -m research.audit`. One warm-up and eleven timed full reads per size. The fixture creates small synthetic events in temporary SQLite storage with a valid chain. At 10,000 rows verification took about 1% of the one-second sleep interval. These warm reads exclude the remaining watchdog work and competing writes. The 100-fold increase in rows raised the median by roughly 69 times. Keep full verification for the current bounded demo. Before long-lived deployment, measure total watchdog duration and storage growth over a representative session. Investigate signed segment checkpoints only if measured delay or retention crosses an agreed budget. Preserve the original audit-fault case.

## Verification boundary

The branch passed 29 Python discovery cases in an ordinary WSL account, three evidence checks separately and seven Rust actuator fixture cases. The graph comparison separately exercised the detector binary. [CI configuration](../.github/workflows/observer.yml) builds the detector, runs its unit tests and runs both live fixtures. The optional NetworkX dependency belongs to research only. The original archive pilot runs offline. The later VMware experiment changed guest settings on isolated cgroups. Existing [guest evidence](../documentation/gp1-final/VM_VALIDATION.md) covers ordinary expiry and audit failure. It leaves process death, external writes, independently measured workload benefit and long-duration overhead open.

## Verification after the gate change

The [pure function](../gp1_demo/pressure_gate.py) receives two completed windows. The [guest harness](../tools/vmware/study.py) owns timing and control requests. The ordinary service has no caller for this experimental decision. [Unit tests](../tests/test_matched_gate.py) cover missing signals and injected sleep. [Transcript tests](../tools/vmware/test_matched.py) alter subsequent performance independently of prior inputs and reject inconsistent actuation or restoration. Final-state readback after ten loaded audit failures exercises the watchdog boundary. There is still no loaded revocation timing guarantee. The [results](MATCHED_RESULTS.md) keep one false solo flag and all adverse peer ratios visible.

## RAM actuator review

The [new duration function](../actuator/src/main.rs) checks authority in Rust before creating the pending entry. The [Rust unit checks](../actuator/src/tests.rs) cover the old duration, enrollment mismatch, an unexpected original value and a disallowed request. The executable still accepts the six-field proposal. A service client cannot set the operator profile. A startup option restricts eligible requests to a single prior and target. The [paired runner](../tools/vmware/study.py) checks the lease state after all responses. Its recovery thread also checks the concurrent fault under contention.

The deployment owner knows the foreground allocation and file cycle in this experiment. The gate alone cannot determine a safe new memory budget. Re-evaluate placement and working set on another host before enrollment. The competing job count is an offline criterion. The actuator has no live visibility into how fast a separate execution of B would have been. The [Rust review](../actuator/README.md) explains the ownership check when recovering a lease.
