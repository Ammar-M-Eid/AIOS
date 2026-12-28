# Ubuntu 26.10 workload pilot

Historical pilot design. See [the matched design](MATCHED_PLAN.md) for current settings and denominators.

[Completed study](WORKLOAD_RESULTS.md) and [all three blocks](workload/MEASUREMENTS.md). Use this plan for reproducibility. The preselected gate is experimental.

The December pilot is exploratory. It tests the pressure and progress rule from [the protocol](PROTOCOL.md) and rehearses recovery on a single isolated guest. It can reject a bad default. Confirmation requires new boots and an application owner's budget.

## Frozen settings

Use a fresh VMware live guest on two vCPUs and 3072 MiB, the local Ubuntu 26.10 ISO, a disposable 512 MiB SATA disk and only loopback. The launcher checks the guest environment. A systemd unit delegates three controllers. The parent sets up disposable sibling groups. Workers drop identity before processing requests. The dashboard and ordinary service stay read-only. Run only inside this fixture.

The foreground worker accepts a scheduled request every 50 ms. Time each response from the scheduled arrival through completion using the monotonic clock. Count delayed starts, responses exceeding a provisional 25 ms deadline and responses exceeding 100 ms. Drain queued requests. A process or read failure invalidates a case. Use nearest-rank percentiles. Each 30-request window yields its 29th sorted value at p95. The small series supports a pilot median across blocks. It cannot qualify p99.

| Resource | Foreground request | Competitor unit | Initial and candidate |
|---|---|---|---|
| CPU | PBKDF2-HMAC-SHA256, 22,000 iterations | Same operation with 2,500 iterations on the same vCPU | CPU weight 100 to 150 |
| Memory | Buffered 4 MiB read and SHA-256 over a rotating 96 MiB working set with 32 MiB allocated | Copy 4 MiB through a 96 MiB buffer | memory.high 64 to 128 MiB |
| I/O | Eight direct 4 KiB reads | One direct 64 KiB read on the same scratch device | Device weight 100 to 150 |

The memory case represents an existing restrictive budget. The CPU and I/O cases represent relative competition. No hard cap is required. Disk access uses a read-only descriptor for the scratch virtual disk. The underlying virtual extent may be sparse. Guest completion counts cover requests handled by the virtual device.

## Assignment and gates

Run one solo case and a contended case with an injected 35 ms delay for each resource. These are diagnostic controls. In each of three blocks shuffle A, B, C and D with Python seed 2610493. A uses the starting settings. B adds the AIOS collector and watchdog. C uses a static candidate in the lab. D runs the collector and watchdog and passes an explicit proposal through the isolated Rust actuator only when both preceding eight-request windows have at least two misses and at least 1% matching cgroup PSI some. Frozen pilot rules are local to the guest.

CPU and pressure use deltas over observed elapsed time. For each foreground window record the peer's completed jobs during the same scheduled 1.5 seconds. Count collector and watchdog CPU time over the evaluation window using process ticks. Timing excludes service startup, proposal handling and waiting for lease expiry. Include any queue that drains after the scheduled end in foreground latency.

Arm F injects an audit error during active work in a separate lease. Check early watchdog withdrawal, readback, journal clearance and an intact target. For the independent six-case control suite require expiry and watchdog rollback for each controller. Use separate trials for future process crashes and competing writers.

## Pilot selection rule

Use equal-weight paired blocks. A candidate must lower the median paired p95 by at least 10% relative to observation and keep at least 80% of background jobs in every pair. Reject any candidate that fails readback or recovery. Compare D against C as well as B. These provisional budgets were selected for this feasibility exercise. They require operator agreement and held-out replication before use. All attempted trials and any fixture failures belong in the report.

## Fixture history

The first workload boot used the initial harness from c398c7a. All six unloaded controls passed. The actuator correctly refused the first dynamic CPU arm because the fixture omitted the delegated group prefix. The initial anonymous-buffer case failed to return a measurement within the 60-second worker alarm. The resulting boot is excluded as a whole, including completed CPU arms. In the next revision we fixed the group naming and used buffered reads from the disposable disk so memory.high could reclaim clean pages. The configurable CPU, I/O and memory values, foreground arrival schedule, gate and comparison criteria stayed fixed.

One deadline or pressure window cannot establish a resource cause. The delay control exposes whether a purely application-induced pause coincides with pressure. The gate sees the two prior windows only. The posterior work window supplies the response measurements. The injected fault case always requests a change so recovery can be tested even when the gate is false.

## Evidence integrity

The second workload boot completed all 36 comparison arms plus the six diagnostic cases and two loaded fault cases. The final I/O test timed out before the actor's candidate value was observed. The harness refused to print its success marker. A timeout does not establish a failed restoration because the requested setting was never observed. The diagnostic prefix is preserved in [incomplete.json](workload/incomplete.json). Never concatenate boots. Run the full sequence with a new disk and the worker identity set at launch. Use the [offline checker](../tools/vmware/study_results.py) to verify the exact arm order, counter coverage, application gates and readbacks.

The work window begins after the fixture observes the setting or abstains. The 10 ms scheduling margin is separate from service response time. The 25 ms budget and background floor are engineering assumptions for this experiment. The p95 comparison uses the 29th order statistic of 30 responses. Window p99 would equal the maximum, so the record uses counts over 100 ms instead. The 35 ms delay is a mechanism check. Artificial sleep may coincide with real contention. Report gate activations on those cases as a warning against causal interpretation.

The third boot completed the 45 cases and printed the study pass marker. The subsequent Python test loader failed to import research.pressure because the auxiliary CD omitted that file. These workload rows are in [packaging-failure.json](workload/packaging-failure.json). The suite stopped before the Rust tests. The fourth image includes the missing module, keeps the same study protocol and launches both workload processes under the policy UID. The final analysis includes a cross-boot check to expose run-to-run differences.
