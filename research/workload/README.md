# Reading the paired workload record

[Findings](../WORKLOAD_RESULTS.md) · [Protocol](../WORKLOAD_PLAN.md) · [Evidence checks](../../tools/vmware/test_study.py)

Each resource has three shuffled blocks of four arms. Every arm starts new foreground and background processes in sibling groups. A keeps the fixture's initial settings. B adds the collector and watchdog. C uses a static candidate. D passes an explicit guest proposal through the service and Rust actuator if both preceding windows show at least two misses and at least 1% matching PSI. The pressure rule belongs to the experiment. The runtime still checks proposal time, run, exact target, process start, required evidence and watchdog health before accepting an action.

Block zero contains the solo run, the contended 35 ms artificial delay and a forced audit fault under load (F). F requires permit withdrawal, journal clearance, an interrupted lease and restoration. The F timing may span two different settings. Exclude these nine diagnostics from policy comparisons. The six independent controls use a sleeping target. Only the six controls have separate revocation timing.

## Measurements

- Each row gives the resource, block, arm, original setting, setting before the measured window, final readback, gate and action. Trial completion requires a surviving foreground worker and zero foreground OOM events. The guest checks its current memory events separately from the watchdog.
- Each pre-window contains eight requests. Work contains 30. Response time includes waiting from scheduled arrival to completion. Requests execute serially at a scheduled 50 ms spacing. The foreground drains queued jobs. p50 and p95 use nearest ranks. Missed counts values over 25 ms and late counts those over 100 ms. Queue time measures the largest start delay. Drain time measures the overrun beyond the offered trace.
- Peer jobs count completed operations during a 1.5-second offered trace with the final job allowed to finish. Units vary by workload. Service CPU uses collector and watchdog process ticks in the evaluation interval. It excludes the actuator, startup and proposal delay. The fixed arm includes lab administration outside that timing interval. PSI uses the change in foreground cgroup some microseconds divided by elapsed time. The CPU column expresses the foreground group's CPU usage relative to one logical CPU. Both intervals include a 10 ms scheduling margin and any drain.
- Foreground peak KiB, memory high events and direct device read counts cover the whole case including history. The I/O case requires recorded operations against device 8:0. The scratch descriptor opens read-only. Direct guest operations can hit a virtualization layer cache.
- Compare runs within a block. For latency, subtract one from the ratio of candidate p95 to reference p95 and multiply by 100. Negative values indicate faster responses. Peer retention is 100 times the ratio of candidate jobs to reference jobs. The table reports medians of run p95 values. The decision uses the median of paired changes, which can differ from a ratio of medians. Evaluate the 10% improvement and 80% peer floor before rounding. B versus A includes observer effects. C versus A uses comparable instrumentation. C versus B includes both the setting and monitoring differences. D versus B includes the actor and proposal path even when D abstains.

## Offline reproduction

From the Git root run `python -B -m unittest tools.vmware.test_results tools.vmware.test_study` and `python -B -m tools.vmware.study_chart` with Matplotlib. [The parser](../../tools/vmware/study_results.py) requires the full matrix and successful completion markers, checks controller and window schemas, and recomputes the gate. The public JSON contains window aggregates. Keep the serial file private. Follow [the runbook](../../tools/vmware/README.md) for a new authorized guest.

## Incomplete attempt

The [44-row pilot](incomplete.json) ended before its I/O fault case could acquire a lease. Its measurements remain separate. The parser requires 45 cases plus suite completion. The test suite validates the incomplete record as a diagnostic prefix and verifies the efficacy summary rejects it. In that fixture the worker switched identities inside Python. This can interfere with access to /proc/PID/io. The serial file establishes a timeout at setting readback. It cannot by itself establish the cause. In the revised fixture the worker starts as the unprivileged account and waits for group assignment before allocating the workload.

## Application deadline diagnostic

Run `python -B -m tools.vmware.check_gate` to recompute the diagnostic. Use arms A and B only, giving six unchanged windows per resource. Each rule uses the two earlier windows. The outcome is at least eight of thirty responses above 25 ms in the following window. This is an exploratory service-level label. There is no independent measurement of queue ownership. The busy baseline measures the foreground cgroup's share of a logical CPU. Host-wide utilization would require separate instrumentation. Count false positives, false negatives and coverage separately. Event-level recall, diagnosis lead time and alarms per hour require longer independent sessions.

## Publication rules

The primary [numeric matrix](results.json) and [console excerpt](guest.txt) come from the same boot. The excerpt retains version, controller, workload, study and suite markers. Raw stdout, host paths, serial identifiers and personal data stay outside Git. The earlier diagnostic boot is never part of the selection sample. Exactly three resource-specific recovery rows run with active workers. Their lease state comes from readback and completed journal checks. Separate six-case controls supply the measured durations.

A/B/C/D classifications represent the requested experiment configuration. Report the actual number of changes by D before interpreting a dynamic benefit. If D abstains, any latency change in that block includes normal guest variability, monitoring and service setup effects. Only settings with replicated benefit and accepted background impact should enter a later operator review.


## Guest provenance

A fresh launcher used the local desktop image fingerprint in tools/vmware/build.sh and the checked-in locked dependencies. The lab used cached extracted boot files and static musl release binaries. Build options were two vCPUs, 3072 MiB and a 512 MiB sparse SATA scratch disk, powered off after the suite. Recorded Python started without bytecode generation. The aggregate transcript omits VM UUIDs, mount names, hardware identifiers, cgroup membership and host-specific paths.

Billing the foreground response from scheduled release includes its admission queue inside the worker. The dynamic comparison starts after a requested setting is observed or skipped. Service overhead uses Linux process ticks and can round short activity to zero. During a fault, the candidate may expire or restore before the end of the 1.5 s work window. Fault completion requires the interrupted journal status. A dropout invalidates the case. The fixture records no independent timestamp for the first completed request after recovery.
