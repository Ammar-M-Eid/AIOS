# What improved under contention on Ubuntu 26.10?

This is the 30-response pilot. The [90-response replication](MATCHED_RESULTS.md) uses the revised gate, matched monitoring and three fresh guest boots. The separate fourth boot contains the positive memory cases.

**Keep the everyday service in observation mode.** A fixed CPU weight of 150 merits a longer trial. Memory tail latency worsened with the higher threshold, and the I/O result changed direction across boots. The pressure rule proposed a change in zero of nine comparison cases. The watchdog restored all three loaded targets after an audit fault.

[Paired measurements](workload/MEASUREMENTS.md) · [Aggregate requests and controls](workload/results.json) · [Sanitized guest excerpt](workload/guest.txt) · [Experiment plan](WORKLOAD_PLAN.md) · [Reproduction](workload/README.md)

## Operation of the comparison

A lease passed through the real Rust actuator only for an eligible D arm or a loaded recovery exercise. A separate lab administrator installed the fixed candidate in C. The CPU and I/O weights rose from 100 to 150. The memory trial raised the foreground soft threshold from 64 to 128 MiB. Its starting point already constrained the application. The everyday dashboard has no write endpoint. No AI model ran.

## Decision and evidence

The Rust permit checks, journal and control readbacks passed on the new guest. Six expiry and audit cases plus three interrupted loaded cases cover the recovery paths. A fixed CPU change retained at least 95.58% of competing work. Doubling the memory threshold cut high events in the first block but more than doubled that block's p95. The pressure-only rule alerted on twelve stable-response windows. No D arm issued a proposal during the main experiment. The selected delivery mode is observation with a separate, opt-in device lab.

## Service and background results

The foreground worker issued real CPU hashing, buffered reads with hashing and direct device I/O. An independent worker competed alongside it. We planned one arrival every 50 ms and charged waiting time to the response. Each cell below is the median p95 across three blocks. Each arm and resource supplies 90 evaluation requests. The rightmost columns compare the fixed candidate in C with the observed baseline in B within each block. A runs the original configuration under contention. D runs the gated lab service.

| Resource | A default (ms) | B observe (ms) | C fixed (ms) | D gated (ms) | C vs B paired p95 | Minimum peer work retained |
|---|---:|---:|---:|---:|---:|---:|
| CPU | 7.549 | 7.808 | 7.294 | 8.023 | −12.96% | 95.58% |
| Memory | 59.956 | 27.869 | 53.688 | 30.041 | +93.36% | 43.55% |
| I/O | 2.719 | 9.692 | 5.386 | 3.580 | −45.39% | 98.69% |

![Trial-level latency and peer tradeoffs for all three resources](workload/paired.png)

The paired-change column uses three ratios, each formed from two arms within a shuffled block. Dividing two column medians gives a different estimate. The pilot asked for at least 10% lower median paired p95 and at least 80% of peer work in each block. Settings were fixed before the primary boot. This is an exploratory comparison. A small sample and different monitoring costs can change which arm looks best. All diagnostic and fault cases are outside those comparisons.

### CPU

The fixed setting reduced p95 by 25.68%, 6.58% and 12.96% against B. It also cleared the exploratory budget on the earlier boot. The C to A median paired improvement was only 5.38%, and none of the 360 contended foreground responses missed 25 ms. The application already met the deadline. CPU gets the first replication slot, with a tighter independent workload goal and the observer held constant in both arms.

### Memory

With the foreground high threshold at 64 MiB, B missed 10 deadlines out of 90. At 128 MiB, C missed 21. Its slowest paired block for the background worker retained 43.55% of jobs. A higher memory.high may reduce reclaim stalls while allowing more resident memory. Here C reduced median pressure and raised median tail latency. Keep the original budget and investigate reclaim, caching and the application's CPU demand separately. No foreground OOM events occurred.

### I/O

All three fixed I/O comparisons beat B, but C versus A changed by +137.64%, −3.27% and +25.26%. Observation itself varied substantially. One B run had a p95 more than ten times its paired A value. On the earlier boot C versus B worsened by a median 31.79%. Each direct-read case registered reads in the guest block counters. VMware can still service a sparse extent from cache. Keep observation as the default and require a preconditioned, representative device before choosing a weight.

## What the policy actually did

The combined rule required two eight-request windows with at least two misses per window and at least 1% matching pressure. It abstained in all nine D comparisons. I/O D met the arithmetic pilot budget even though it never wrote a setting. That result illustrates the size of guest variability. Its second block was 264.06% slower than observation. No causal benefit can be assigned to D.

In the 18 untreated A and B windows, the progress outcome occurred twice, both in memory. The combined rule missed both, giving 0 true positives, 0 false positives, 16 true negatives and 2 false negatives. Pressure alone raised 12 false alerts on CPU and I/O. Two of three artificial delays passed the combined rule despite the application adding 35 ms of sleep. The delayed controls recorded gate outcomes only. [Diagnostic counts](workload/signals.json)

The recommended next rule starts with application deadline breaches, checks the specific leaf's event counters and resource pressure, and requires sustained peer impact within an agreed limit. In particular, check changes in memory.events high alongside reclaim and progress. Validate the rule on separate runs before permitting an adaptive action. The harness has no model or dashboard write route.

## Watchdog and rollback

The isolated actuator used the stricter permit parser. The final boot passed 29 Python tests and seven Rust actuator tests, including rejection of malformed watchdog input. The observer retained its read-only default. The guest shut down after the success marker.

| Control | Applied to expiry restoration (ms) | Applied to audit recovery (ms) | Permit loss to restoration (ms) |
|---|---:|---:|---:|
| CPU weight | 2010.8 | 408.5 | 25.5 |
| Memory high | 2004.1 | 409.9 | 40.7 |
| I/O weight | 2003.8 | 407.4 | 77.3 |

The six sleeping-target cases verified application and restoration by kernel readback and journal clearance. The harness polled every 25 ms. Observed intervals are single samples. The three additional audit trials ran against busy workers. All three verified a temporary setting, an interrupted lease, permit withdrawal and a cleared journal. CPU and I/O returned to 100. Memory returned to 64 MiB. The loaded records carry final states only. There is no measured loaded recovery-time distribution. Process crashes and external writers need dedicated fault cases.

## Reproducibility

The VM ran the guest harness from revision 89f9289 after Python source formatting. Source used at launch and the checked-in workload have identical Python syntax trees. Researchers can reproduce the offline checks in [the workload folder](workload/README.md). Rebuild a fresh disposable VM using [the runbook](../tools/vmware/README.md) to repeat the live comparisons.

## Evidence boundary

One complete boot on VMware Workstation used Ubuntu 26.10, Linux 7.3.0-9-generic, Python 3.14.8, two virtual CPUs, 3072 MiB and a 512 MiB disposable scratch disk. The scheduler was mq-deadline. The operator used local verified media and kept the virtual network disconnected. Both workers ran under a non-root account in sibling cgroups. Only the guest issued workload traffic. All study disks belong to the disposable lab.

The final boot completed 45 cases with 1,350 evaluation responses and 720 prior responses. This includes 1,080 evaluation responses in 36 randomized arms and 270 in nine diagnostics. Each resource has three paired blocks. The study used the same VM configuration and seed across boots. The fixed changes were lab settings, and only loaded F forced a lease on this boot. The 30-request windows and virtualized timer noise limit tail estimates. The [fixture history](WORKLOAD_PLAN.md) records the naming rejection, worker timeout, incomplete I/O case and missing module. The [earlier boot](workload/packaging-failure.json) has a complete workload matrix and failed the subsequent import check. We excluded it from the primary computation.

These measurements extend the earlier [research comparison](COMPARISON.md). The paired background-work floor follows the shared-resource question investigated by Heracles. Foreground p95 here describes timed kernel and cryptographic work in a small guest. The production throughput and tail-latency figures in [the cited research](SOURCES.md) use different services and hardware. The next experiment needs independent boot order, a larger request sample, application-level workloads, an operator-defined deadline and separate matched monitoring in the fixed arm.
