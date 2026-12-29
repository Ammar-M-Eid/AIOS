# Paced RAM startup on Ubuntu 26.10

**12 of 810 deadlines missed, all in the first 30 requests of their burst.** Nine paired blocks passed the registered screen. The paced profile qualifies for this guest experiment. Observation stays the default. The split reader remains the archived reference.

[Boot B](../../research/ram-window/paced/boot-1.txt) | [Boot R](../../research/ram-window/paced/boot-2.txt) | [Boot T](../../research/ram-window/paced/boot-3.txt) | [Replay result](../../research/ram-window/paced/summary.json) | [Plan](../../research/RAM_WINDOW_PLAN.md)

## Qualification

| Series | Total misses / 810 | Early / 270 | Interpretation |
|---|---:|---:|---|
| Original | 235 | unavailable here | [Reserved reference](../../research/RAM_RESERVED_RESULTS.md) |
| Improved | 120 | unavailable here | [Deadline study](../../research/RAM_DEADLINES.md) |
| Split | 25 | 22 | [Frozen comparison](../../research/RAM_TAIL.md) |
| General queue | 75 | see study | [Rejected startup](../../research/RAM_STARTUP.md) |
| Tiled | 26 | 26 | [Rejected tiled](../../research/ram-window/tiles/summary.json) |
| B, concurrent observation | 761 | 229 | Baseline |
| R, concurrent reference | 83 | 23 | Eight admissions |
| T, paced tiles | 12 | 12 | Nine admissions |

Median paired p95 changed by -99.166% against B. The three boot medians were -99.311, -99.166, -97.935%. Median block p95 was 10.484 ms against 13.103 ms for R. Median T first response was 15.537 ms with 1.642 ms median setup. Eight of nine first responses met the deadline. The minimum T retention was 141.9464% of B and 89.6497% of R. Each row uses exact 5T >= 4B and 5T >= 4R comparisons on completed 4 MiB jobs. All rows have identical verified foreground digests.

| Boot.block | Order | B jobs | R jobs | T jobs | R misses | T misses | T p95 ms | T wait ms | T max lag ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.1 | BRT | 6,982 | 10,758 | 10,615 | 3 | 0 | 11.523 | 7.067 | 3.780 |
| 1.2 | RTB | 6,734 | 10,972 | 10,973 | 1 | 0 | 10.484 | 5.732 | 1.952 |
| 1.3 | TBR | 5,693 | 10,981 | 10,425 | 1 | 0 | 12.102 | 7.375 | 1.361 |
| 2.1 | RTB | 7,126 | 10,652 | 10,612 | 10 | 1 | 9.995 | 0.196 | 0.691 |
| 2.2 | TBR | 6,980 | 10,621 | 10,870 | 1 | 1 | 12.638 | 6.554 | 0.916 |
| 2.3 | BRT | 6,773 | 9,958 | 10,860 | 2 | 0 | 9.575 | 4.941 | 1.378 |
| 3.1 | TBR | 6,336 | 10,915 | 10,585 | 1 | 10 | 162.799 | 9.046 | 157.823 |
| 3.2 | BRT | 7,276 | 10,871 | 10,625 | 1 | 0 | 8.088 | 0.218 | 0.931 |
| 3.3 | RTB | 7,121 | 11,275 | 10,108 | 63 | 0 | 10.043 | 0.207 | 2.461 |

Each arm issued 810 requests across nine 4.5 s windows, 20 scheduled requests/s. The T peer finished 95,673 copies versus 97,003 R and 61,021 B. Eight T responses exceeded 100 ms. The largest was 207.815 ms. The first 30 comparison uses 270 releases and includes all opening failures. At the registered thresholds the result is **pass**. Stop here under the predefined rule.

## Where time went

In boot 3 block 1, T started its first request 0.354 ms after release. Initialization consumed 1.112 ms within 108.741 ms active wall time. Primary and helper CPU accounted for 11.462 and 8.252 ms respectively. The fifth request finished at 407.815 ms relative to burst start against a release at 200 ms. The sixth started 157.823 ms behind schedule. Requests 7 to 10 then missed despite under 25 ms of active time each. Request 11 met its deadline. Eight of the twelve misses across the series exceeded 25 ms of active work.

The primary thread accumulated 9.046 ms of measured run-queue wait from after issue 1 to just before completion 10. It omits initial dispatch, helper wait and host scheduling. A counter read adds work to requests 1 and 10 in all arms. Zero or non-increasing counters were encoded as null by this revision. The sharper replay bound now subtracts issue 1. All T bursts had zero scored memory PSI and zero memory.high increments. The wider trial also covers preconditions. Its counters have a different scope. No trial recorded OOM. Guest contention, helper delay and vCPU descheduling remain possible. No independent host trace establishes the cause.

## Measurement coverage

Use timing_ns triples in each work row for issue, finish and active duration relative to the window origin, in ns. Request i is due at i * 50,000,000 ns, starting at zero. Response includes release lag. The primary and sibling clocks are thread CPU samples and can overlap. The setup clock covers mapping and lane setup. It does not isolate every first-touch fault. The trials include placement, useful copies, peer pause counts, admission, readback, end setting, recovery, service CPU and loaded fault rows. Separate fault counts, context switches, CPU and I/O PSI, throttling time, per-request scheduler delay, isolated first-touch cost, actual pause durations and VMware ready time are unavailable.

Pauses are requested only for admitted T and loaded F on every fourth completed copy during the first 500 ms, bounded by the lesser of 250 us and remaining time. Sleep can overshoot. The recorded counts and byte checks corroborate eligibility. They cannot reconstruct every sleep. The primary ran on guest CPU 0, the helper and peer on CPU 1. The balanced first arms rotate across blocks. T also changed the reader and had one extra admission against R. Comparing with historical tiles cannot isolate the effect of pacing.

## Provenance and replay

Three new offline VMware Workstation guests ran in B/R/T sequence from f28dadd062db6af69454a7c9e4f5d25d8e96100c, two vCPUs, 3072 MiB, one fresh 512 MiB disk each and the repository reservation profile. Each boot passed six control trials, 41 Python tests and nine Rust tests. The loaded revoke-to-restore intervals were [52.15, 25.51, 25.51] ms. The 18 control trials and three loaded faults all passed recovery checks. There were no discarded trials. The launchers reused the verified cached extraction procedure and prior static executables checked against the tiled image. Kernel and Python versions appear in each excerpt. Only allowlisted study markers, synthetic rows and test verdicts are retained. Replay of those records matched scoring from private serial streams.

| Image | SHA-256 |
|---|---|
| Desktop ISO | 19efc38dde60055b192526bfbba075ac1da23992f1b006ddd41cbd30db0d9b0c |
| B | 87e1d244a095d060f38d808d68b161850d5717a2bb92b0eaaf4d415b0ead1f52 |
| R | 98679d11502d83121970f24b877cf5802f7b42fc34873c2b9d85ab2ffe217ec8 |
| T | f620eb5dcfac09a047fc77b2deda558f5f6feee52f25e1a6baed1bb6d5076ee |

Run from the checkout root with Python 3.11 or newer in Bash.

```bash
python3 -B -m tools.vmware.tail --direct-peer --split-checks --startup --tiled --paced research/ram-window/paced/boot-{1,2,3}.txt
```

## Distribution of all scored observations

Nearest rank. Time in ms and jobs in copies. The acceptance rule uses block p95, not the pooled request percentiles below. Lease timings cover admitted rows only.

| Arm | Metric | n | Mean | Median | p95 | p99 | Max |
|---|---|---:|---:|---:|---:|---:|---:|
| B | issue lag | 810 | 792.0549 | 720.8418 | 1971.2696 | 2175.6838 | 2288.1987 |
| B | response | 810 | 857.0941 | 780.9415 | 2024.1796 | 2232.3347 | 2338.1919 |
| B | active | 810 | 65.0374 | 53.2969 | 125.1650 | 140.4608 | 150.3966 |
| B | front CPU | 810 | 17.7036 | 17.1892 | 25.0920 | 30.0735 | 39.9995 |
| B | wait through job 10 | 9 | 15.5868 | 17.9606 | 24.2780 | 24.2780 | 24.2780 |
| B | peer copies | 9 | 6780.1111 | 6980.0000 | 7276.0000 | 7276.0000 | 7276.0000 |
| B | decision_ms | 9 | 0.0422 | 0.0400 | 0.0500 | 0.0500 | 0.0500 |
| B | service_cpu_ms | 9 | 48.8889 | 50.0000 | 70.0000 | 70.0000 | 70.0000 |
| R | issue lag | 810 | 27.7435 | 0.1451 | 251.0724 | 632.0696 | 730.2619 |
| R | response | 810 | 40.4676 | 6.9735 | 301.5075 | 693.4399 | 780.2546 |
| R | active | 810 | 12.7196 | 6.7429 | 45.6103 | 96.3380 | 140.3153 |
| R | front CPU | 810 | 8.3183 | 6.1897 | 18.8216 | 37.6593 | 83.8798 |
| R | helper CPU | 720 | 3.3120 | 3.0382 | 4.5763 | 8.2562 | 21.8113 |
| R | wait through job 10 | 9 | 8.6723 | 8.9733 | 14.2409 | 14.2409 | 14.2409 |
| R | peer copies | 9 | 10778.1111 | 10871.0000 | 11275.0000 | 11275.0000 | 11275.0000 |
| R | decision_ms | 9 | 189.9233 | 228.2200 | 305.3400 | 305.3400 | 305.3400 |
| R | service_cpu_ms | 9 | 33.3333 | 30.0000 | 40.0000 | 40.0000 | 40.0000 |
| R | lease_ms | 8 | 6026.9288 | 6029.2850 | 6033.0500 | 6033.0500 | 6033.0500 |
| T | issue lag | 810 | 1.3228 | 0.1368 | 0.3921 | 41.3416 | 157.8232 |
| T | response | 810 | 8.1203 | 5.6716 | 11.5233 | 91.3359 | 207.8153 |
| T | active | 810 | 6.7933 | 5.5049 | 10.7530 | 24.0733 | 108.7407 |
| T | front CPU | 810 | 5.9192 | 5.4250 | 8.2279 | 14.3414 | 50.7562 |
| T | helper CPU | 810 | 2.8223 | 2.5890 | 3.4293 | 8.0058 | 20.6569 |
| T | wait through job 10 | 9 | 4.5927 | 5.7319 | 9.0460 | 9.0460 | 9.0460 |
| T | peer copies | 9 | 10630.3333 | 10615.0000 | 10973.0000 | 10973.0000 | 10973.0000 |
| T | decision_ms | 9 | 240.1044 | 278.2500 | 307.3500 | 307.3500 | 307.3500 |
| T | service_cpu_ms | 9 | 37.7778 | 40.0000 | 50.0000 | 50.0000 | 50.0000 |
| T | lease_ms | 9 | 6022.3489 | 6025.4400 | 6034.0700 | 6034.0700 | 6034.0700 |

## Registered verdict and residual delays

The other two T misses landed at request 6 in boot 2, blocks 1 and 2. The opening of boot 3 accounts for ten of twelve misses. Median p95 passes the lab gate even though the first T block on boot 3 had a p95 of 162.799 ms. The reader, sleep behavior and a single additional gate admission differ from R. Attribute the result to the complete profile. No host scheduler trace isolates the effect of pacing.

Reproduce the offline comparison with the checked-in command above. Review the first ten timing rows of T in boot 3 block 1 before claiming that the 25 ms goal is solved. The early criterion uses the registered first 30 requests, the scheduling probe uses the first ten and the foreground digest covers all 90.

### Scoring details

The redacted transcripts are complete for every scored job. In T, boot one had no failures, boot two had two and boot three had ten. All three boots used the same base ISO and different opening profiles. A long response can delay its successors, so per-job misses within a block are correlated. The registered unit is the paired block within an independent launch. The 12/810 point estimate cannot be used as an independent per-request failure probability for a different environment.


The [peer replay](../../tools/vmware/test_startup.py) is also checked in Linux automation. Each unrounded pair uses 5T >= 4B and 5T >= 4R.
