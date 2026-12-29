# Runtime cost and measurement limits

## Observation path on WSL2

For an unprivileged single-process reader on Python 3.14.4 and kernel 6.18.33.1-microsoft-standard-WSL2, the mean time from a scheduled collection loop entry to reading status was **2.051 ms**. A separate ten-sample loop averaged 1.191% of a single CPU. The system ran as nobody using synthetic evidence and private Linux storage.

[RAM latencies and foreground budgets](RAM_STARTUP_FINAL_RESULTS.md) | [Measurement code](../../tools/measure_observer.py) | [Observer end-to-end probe](../../gp1_demo/measure.py) | [Historical budgets](../../gp1_demo/README.md)

Run `python3 -B -m tools.measure_observer` from a built checkout as a normal account. It targets one process and uses 30 timed frames at 200 ms. Verification uses 21 local repetitions at each size. The nearest rank definition rounds upward. On this short sample p99 equals max. The detector row includes launching the Rust CLI for one two-thread cycle. Status and history include SQLite projection time. Watch includes chain validation and heartbeat. Save includes retention and synchronous commit. Decision measures the default disconnected path. No socket, browser layout, GPU, remote model or controller is included. Init covers opening the private stores, with one startup observation. Wall-clock sample lag includes wakeup delay relative to the original 200 ms schedule.

| Metric in ms | n | Mean | Median | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| init_ms | 1 | 3.39005 | 3.39005 | 3.39005 | 3.39005 | 3.39005 |
| release_lag_ms | 30 | 0.21986 | 0.21954 | 0.36754 | 0.49205 | 0.49205 |
| collection_ms | 30 | 0.54790 | 0.50865 | 0.73686 | 0.83928 | 0.83928 |
| collection_cpu_ms | 30 | 0.55393 | 0.51482 | 0.74368 | 0.84770 | 0.84770 |
| decision_ms | 30 | 0.00207 | 0.00199 | 0.00332 | 0.00337 | 0.00337 |
| save_ms | 30 | 0.39891 | 0.38767 | 0.48517 | 0.53978 | 0.53978 |
| watch_ms | 30 | 0.78811 | 0.69268 | 1.37883 | 2.19024 | 2.19024 |
| status_ms | 30 | 0.28581 | 0.27721 | 0.33252 | 0.54977 | 0.54977 |
| issue_to_status_ms | 30 | 2.05113 | 1.93720 | 3.11867 | 3.82415 | 3.82415 |
| history_ms | 30 | 0.40555 | 0.38099 | 0.69775 | 0.71277 | 0.71277 |
| detector_ms | 30 | 0.63387 | 0.57303 | 0.83538 | 2.06608 | 2.06608 |
| verify_10_ms | 21 | 0.12522 | 0.11292 | 0.20565 | 0.23259 | 0.23259 |
| verify_100_ms | 21 | 0.18807 | 0.18611 | 0.21546 | 0.23112 | 0.23112 |
| verify_1000_ms | 21 | 1.28739 | 1.28102 | 1.52601 | 1.66141 | 1.66141 |
| verify_5000_ms | 21 | 5.57368 | 5.33474 | 7.19673 | 8.42225 | 8.42225 |

The maximum resident high-water mark for the Python measurement harness was 29,440 KiB. The two files consumed 147,456 bytes after 30 samples. Collection CPU is process time measured around the sampler. Service RSS includes the interpreter, and no particular allocation was attributed to the dashboard. For the separate `python3 -B -m gp1_demo.measure` run, elapsed time was 9.11 s, child peak RSS 28,536 KiB and SQLite size 53,248 bytes. Both probes used their own PID. No host resource controls were involved.

### Chain and storage costs

Audit size was 12,288, 28,672, 167,936, 774,144 bytes at 10, 100, 1,000 and 5,000 synthetic records respectively. The watchdog scans a consistent snapshot all the way from event one and compares sequence and digest at the end. Small stable timings do not bound the cost at 128 MiB. The digest calculation is linear in payload size. At 5,000 events this scan still completed within 8.422 ms here. Reject a site budget if the full scan plus publication can outlast the three-second heartbeat. An unsupported store requires supervised rotation. Sampling, actuation and auditing remain independent failure domains. Empty, denied or unmeasured readings have no implied numeric value.

## Target comparison

The [three paced launches](../../research/ram-window/paced/summary.json) used Ubuntu 26.10 guests on the same workstation. Each T admission includes policy and socket wait. The controller CPU entry is a jiffy-based estimate for the instrumented services over the work window. It has coarse resolution and cannot attribute cost separately to each worker. The recovery rows use measured revocation through restored readback and cleared pending state. First response, release lag, service time, CPU and useful peer throughput appear in the [guest report](RAM_STARTUP_FINAL_RESULTS.md). The 25 ms registered limit is release-to-finish. Each arm has 90 requests per block.

| Guest metric in ms | n | Mean | Median | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| T decision_ms | 9 | 240.1044 | 278.2500 | 307.3500 | 307.3500 | 307.3500 |
| T service_cpu_ms | 9 | 37.7778 | 40.0000 | 50.0000 | 50.0000 | 50.0000 |
| T lease_ms | 9 | 6022.3489 | 6025.4400 | 6034.0700 | 6034.0700 | 6034.0700 |
| Unloaded expiry | 9 | 2008.4667 | 2009.1000 | 2031.0000 | 2031.0000 | 2031.0000 |
| Unloaded revoke to restore | 9 | 50.9889 | 51.1000 | 75.7000 | 75.7000 | 75.7000 |
| Loaded revoke to restore | 3 | 34.3900 | 25.5100 | 52.1500 | 52.1500 | 52.1500 |

For release qualification use separate severity budgets, process limits, browser cost, long-running contention and an idle/control reference under the same target kernel. Product thresholds and host headroom need owner approval. All values here are direct observations or arithmetic on those observations.


## Safety recheck

These two disposable control guests use ordinary two-second leases and synthetic watchdog corruption. They are excluded from all RAM scores. The six forced cases used CPU, memory and I/O on each guest.

| Readback interval in ms | n | Mean | Median | p95 | p99 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| Python suite 54, expiry | 3 | 2017.800 | 2017.700 | 2032.900 | 2032.900 | 2032.900 |
| Python suite 54, revoked | 3 | 61.067 | 51.000 | 104.500 | 104.500 | 104.500 |
| Python suite 55, expiry | 3 | 2014.633 | 2010.600 | 2023.800 | 2023.800 | 2023.800 |
| Python suite 55, revoked | 3 | 25.467 | 0.100 | 76.200 | 76.200 | 76.200 |

Expiry includes the requested two-second duration. Fault recovery starts at observed permit loss. See the [control readbacks](CLOSEOUT_CONTROLS.json) for per-resource coverage. Synthetic timing proves the measured response on those runs only.
