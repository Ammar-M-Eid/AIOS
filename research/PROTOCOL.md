# Next comparison on the Ubuntu 26.10 guest

**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](MATCHED_RESULTS.md) and [reproducible evidence](matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

## Decision to test

Can a simple observer identify sustained loss of useful work at a lower false-alarm rate than a utilization threshold? Can a separately approved actuator improve foreground latency while keeping background work within budget? These are separate experiments. The second depends on a safe first stage. The initial workload pilot is documented above. The longer independent confirmation remains proposed. The archived results in [the pilot](COMPARISON.md) supply no additional independent runs.

## Stage A. Observation and labeling

1. Start each pair from a consistent guest state. Record kernel, CPUs, RAM, storage scheduler, device, PSI availability and cgroup ancestry. Use disposable storage. Record idle activity before assigning order. Reject a run for explicit instrumentation loss and preserve its reason. Retain noisy but valid runs.
2. Compare a foreground application alone and with a competing job. For each resource pair ordinary contention with a deliberately stalled application under the same offered load. Counterbalance the order with a saved random seed. Collect separate memory runs with complete probe evidence. Keep flow control, lock fixtures and resource stalls in separate strata.
3. Measure completed requests, issue and finish timestamps, outstanding requests, errors and independent progress events on a monotonic clock. Define the application's response-time goal with its owner before collection. Use the same arrival trace in every arm. Count timeouts explicitly to avoid making a slower arm look faster by dropping requests.
4. Evaluate CPU busy as the negative baseline, resource-specific PSI avg10 and interval PSI. Test the proposed rule “sustained pressure plus a missed progress target” alongside a progress-only baseline. Use prior intervals as inputs and the next interval's application outcome as the reference. For lock diagnosis, compare reported waits with independently logged lock histories. A timeout alone cannot supply a cycle label.
5. Keep entire captures, including warm-up and recovery, in one split. Use independent hosts or boots for final confirmation. Record missing coverage, false alarms per hour, event recall, time to first correct verdict, time to unknown and late alerts. Count one sustained event once. Fit thresholds on development runs and freeze them before held-out collection. Exclude the filenames, condition, timestamps identifying runs, probe result fields and future progress from detector inputs.

## Stage B. Only in a separately authorized isolated guest

Use the [VM runbook](../tools/vmware/README.md) as the boundary. The new study enables busy workers separately from the sleeping control suite. Use the approved fixture boundary for any later replication. Never run workload or fault injection on the development host.

| Arm | Configuration | Effect estimated |
|---|---|---|
| A | Linux defaults and independent recorder | Foreground response and background work |
| B | Same plus the day-to-day AIOS observer | Monitoring cost versus A |
| C | Fixed owner-approved resource setting | Benefit available from static tuning |
| D | Gated policy with short leases and readback | Incremental value over B and C |

Randomize the arm order within matched blocks. Keep host, workload revision, offered traffic, device and duration constant within each block. Begin with a small feasibility series to estimate **between-block** variance. Choose a minimum useful effect and background work floor with the operator. Determine the confirmation sample size from that variance and precision goal before opening confirmation data. Store one result per complete block for inference. Resample whole blocks for uncertainty intervals. Publish run counts, exclusions, medians and paired differences. A p99 needs enough completed requests in each run to describe the tail. Publish request counts and the percentile method.

For CPU, hold sibling competition constant and measure received CPU time and completed jobs. For memory, quantify reclaim, application latency, pressure and OOM events. For I/O, use a verified device controller and compare per-group bytes, operations and latency. Give the application independent value beyond its controller setting.

## Acceptance and stop conditions

- Keep the service read-only if the baseline cannot be matched, the device lacks support, labels conflict or the outcome is inconclusive.
- Stop an approved trial on a changed identity, stale permission, wrong readback, missing audit, unresolved journal, unexpected OOM or foreground breach of the agreed safety budget. Record the fault and require owner review.
- Check restoration after expiry, permission loss and separate crash points. Treat a competing writer as a separate case. Verify that another owner's setting survives. Test restart handling in disposable fixtures first.
- Prefer the simpler static configuration when its results meet the same predeclared targets. Advance adaptive changes only when the paired uncertainty interval supports the agreed benefit, the background floor holds and recovery passes independently.

## Result record for each arm

Keep the private record under a random block ID. Include the build, guest image digest, arm, trial order, workload revision, phase clock, offered and completed requests, error and timeout counts, p50/p95/p99 latency in ms, background work per second, observer CPU seconds, peak memory, pressure, applied setting, prior and final readback, fault event, permit loss, restoration and journal status. Publish reviewed aggregates only. Sources [1, 6–9, 11](SOURCES.md).
