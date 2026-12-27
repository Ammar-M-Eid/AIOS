# Reproduce the matched measurements

The three primary boots use the same launcher made from revision 7f80c29. Each starts a fresh Ubuntu 26.10 live session, private disk, delegate and worker groups. Each guest shuts itself down after the suite. [Design](../MATCHED_PLAN.md) · [Guest runbook](../../tools/vmware/README.md) · [Frozen gate](../../gp1_demo/pressure_gate.py).

| Boot | Public order seed | Order source | Readable record |
|---|---:|---|---|
| 1 | 961639184 | Independent guest boot | [Windows and controls](boot-1.txt) |
| 2 | 1793320993 | Independent guest boot | [Windows and controls](boot-2.txt) |
| 3 | 1380725497 | Independent guest boot | [Windows and controls](boot-3.txt) |

The seed XORs the low 31 bits of the guest boot identifier with the fixed experiment constant. Raw identifiers stay private. Validate the random arm order by recomputing it from the public seed. The scratch volumes were new and read-only during request processing. A fresh boot resets guest state. Host cache and scheduling noise can persist.

## Offline verification from the repository root

```sh
python3 -B -m tools.vmware.matched research/matched/boot-1.txt research/matched/boot-2.txt research/matched/boot-3.txt
python3 -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched
python3 -B -m tools.vmware.matched_chart
```

The first command prints the primary [numeric record](results.json) with its paired summary. The figure command requires Matplotlib. The tests replay the public transcripts, check the two gate rules from the prior evidence, ensure the schedule and settings match, and check the published summary. The transcript contains allowlisted aggregates, suite markers and release strings. Keep complete VMware logs, local paths, credential material and raw process identities off the public remote.

## Counting evidence

Each guest contains three resource strata. Each stratum includes a solo run, delay control, three random four-arm blocks and one under-load fault. The six independent sleeping-target cases occur before the matrix. One active window schedules 90 foreground responses after two eight-response history windows. The evaluation is 4.5 seconds of scheduled arrivals plus drainage. Each timed arm submits 810 evaluation requests per resource over nine paired blocks. Each block, not each request, provides a paired effect. No filtering by speed or gate acceptance occurs. The controls and forced audit cases do not enter policy comparisons.

See the [pilot measurement dictionary](../workload/README.md) for timing units and worker operations. Changes in this study include:

- All arms run the same two-process collector and watchdog with a Rust actor and foreground enrollment. Collector interval is 0.4 s. The service CPU measure counts only the two Python processes during work. Timer ticks can round to zero. The actuator, startup and decision wait lie outside that metric.
- The runtime selects A by the old deadline and PSI rule and D by the revised rule. B only observes. C installs the lab setting throughout the window. A and D use one short lease when selected. Once that lease expires the remaining responses run at the original setting. F forces a loaded change followed by audit corruption. A live permit and identity checks remain mandatory.
- active_misses counts requests whose resource job took longer than 25 ms excluding injected application sleep and delay waiting to start. missed counts scheduled-release responses over the same budget. late counts responses above 100 ms. early_p95 covers the first 30 requests, including any backlog. p95 covers the 86th response in sorted order out of 90.
- high_delta is the change in foreground memory.events high across that specific window. high_events is the cumulative count across the entire case. PSI some is the foreground pressure total in microseconds divided by monotonic elapsed time in microseconds and expressed as percent. The gate uses rounded values as recorded. A missing signal or reset makes admission ineligible and a failed instrument prevents a complete study marker.
- Each paired value is 100 times the ratio of two p95 measures minus 100. Negative values indicate lower latency. Peer retention is 100 times candidate background jobs divided by paired reference jobs during the same scheduled duration. Jobs are comparable within one resource. The pilot screen checks median change at most -10% and every peer ratio at least 80%. Several cases can have favorable ratios even when their setting never changed.
- B supplies the primary predictive labels. A positive means at least 23 misses in its next 90 responses. The solo and application-delay records are separate diagnostics. Keep direct intervention results out of predictive performance estimates. Report positive and negative denominators and treat zero denominators as undefined.

## Reproduction boundaries

For a new authorized experiment follow the [VMware instructions](../../tools/vmware/README.md). Request a fresh lab and disk for each boot. Preserve launcher identity and use the same host in sequence. A new boot will produce a fresh randomized order. Recovery records under load verify final values and journal state. The six sleeping-target trials per boot separately time expiry and monitor revocation. Polling can observe several changes at once.

## Rebuild the supplemental memory table

    python3 -B -m tools.vmware.matched --reclaim research/matched/reclaim.txt

The separate [transcript](reclaim.txt) uses seed 2105465854 and [revision f8e3b34](../../research/RECLAIM_CHECK.md). Each foreground request reads three consecutive regions. The command computes paired changes, peer retention and both predictions on B. The [JSON record](reclaim.json) retains 15 cases. Tests compare this transcript to that record and reject pooling with the primary boots. The public excerpt omits private system information and terminal escape sequences.

The primary launcher SHA-256 was 89224e1727bffe61874a55144daf02560a1acd810435557cfd3c88e5e9f8a550. The supplementary launcher SHA-256 was dd9c306d9a3d56e4322ba3115de1426709f9418c7891b9e12a740b455a76b981. These values identify the local build products. A rebuild can differ in timestamps and toolchain. The guest kernel reported 7.3.0-9-generic. Python reported 3.14.8. The public VM template and [builder](../../tools/vmware/build.sh) specify the checks and media digest.
