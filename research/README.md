# AIOS research and engineering review

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../research/RAM_TAIL.md) · [Three-page comparison](../research/ram-window/RAM-tail.pdf) · [Timing summary](../research/ram-window/split/summary.json) · [Rejected trial](../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../research/RAM_DEADLINES.md) · [One-page results](../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../research/ram-window/deadline/summary.json)

**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Two-page PDF](matched/Ubuntu-26.10.pdf), [matched results](MATCHED_RESULTS.md) and [reproducible evidence](matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

[Read the workload report](workload/Ubuntu-26.10.pdf) and [the earlier nine-page research review](AIOS-Research.pdf).

**Keep the Rust cycle detector for enrolled locks. Use Linux pressure readings to explain resource contention. Require a measured application slowdown before recommending a resource change.** The guest tested the gate and exposed missed memory deadlines. See the workload study for its limitations. The daily service runs in observation mode.

This review starts at [the defense revision](https://github.com/Ammar-M-Eid/AIOS/tree/1267e80). The experiments use archived trials, synthetic lock graphs and a read-only observer. Ubuntu 26.10 remains the deployment target. The timings for the detector and observer come from WSL2.

| Question | Result | Decision |
|---|---|---|
| Does the detector find the expected cycles? | Agreement with an independent graph library on 775 of 775 snapshots. | Keep the specialized implementation for one blocking wait per thread. |
| Which sensor detects a stall? | Both CPU trials reached 100% busy. The two I/O runs already differed before load. | Use short and smoothed readings for diagnosis. A universal threshold would be premature. |
| What happens to performance under load? | The fixed CPU weight cut paired p95 by 12.96% against observation. Higher memory.high raised p95 by 93.36%. | Retain observation. Repeat CPU with matched instrumentation. |
| How expensive is observation? | Five fresh launches used a median of 1.114% of one CPU. | Measure the full service under the intended workload before setting an overhead budget. |

## Evidence

- [Published results and AIOS measurements](COMPARISON.md) explains where a numerical comparison is meaningful.
- [Software review against engineering books and primary documentation](SOFTWARE_REVIEW.md) traces findings to implementation files, regression tests and unresolved risks.
- [Next experiment](PROTOCOL.md) specifies the comparison groups, workload outcomes and stopping rules.
- [Reading list](SOURCES.md) links each source to the decision it informs.
- [Earlier research inventory](../documentation/research-and-evidence/README.md) contains the original source register and semester artifacts.

## Reproduce the measurements

Run commands from the Git root. Use an ordinary Linux account and build the detector using [the existing instructions](../gp1_demo/README.md). Install NetworkX 3.7 in an isolated research environment for the graph comparison only. The graph runner expects the Linux executable at gp1_demo/deadlock. Timing includes process creation. Keep the raw archives on the owner's machine.

```sh
python3 -B -m research.graphs
python3 -B -m research.observer
python3 -B -m research.audit
python3 -B -m research.pressure /path/to/private/manifest.json
python3 -B -m unittest discover -s tests -p test_research.py
python3 -B -m unittest discover -s tests -p test_inventory.py
python3 -B -m unittest tools.vmware.test_results
```

The scripts print JSON. Compare output to [graphs](graphs.json), [observer](observer.json) and [pressure](pressure.json). Timing varies across runs. The pressure reader requires a trusted schema 1 collector manifest and checks digests and archive structure first. The private pilot ran on Windows with the standard Python library. It emits aggregate values only. Its time windows are specific to this protocol. A new capture schedule needs a separate analysis plan.

## Reading the RAM tail score

Replay [the six launches](RAM_TAIL.md) under the predeclared study profile. Preserve the first series and its failed background comparisons even if the direct destination passes. The exact evidence stores 90 request clock triples per timed arm, with two earlier eight-job histories, so calculate misses from nanoseconds. The former 120 score only has aggregate windows. Keep the historical boot 2 cases in the [regression suite](../tools/vmware/test_tail.py).
