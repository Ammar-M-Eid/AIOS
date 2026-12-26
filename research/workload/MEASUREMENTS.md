# Independent checks on the workload matrix

[Interpretation](../WORKLOAD_RESULTS.md) and [measurement definitions](README.md). A block is the analysis unit. Each arm served 90 evaluation requests over three blocks. All delay, fault and solo records are excluded from this first table.

| Workload | Arm | Median p50 ms | Median p95 ms | Above 25 ms | Above 100 ms | Peer jobs | Foreground PSI % | Service CPU ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| CPU | A | 6.747 | 7.549 | 0/90 | 0/90 | 2679 | 6.99 | 0.0 |
| CPU | B | 6.730 | 7.808 | 0/90 | 0/90 | 2667 | 6.78 | 0.0 |
| CPU | C | 5.999 | 7.294 | 0/90 | 0/90 | 2592 | 5.18 | 0.0 |
| CPU | D | 7.293 | 8.023 | 0/90 | 0/90 | 2664 | 7.24 | 10.0 |
| Memory | A | 18.916 | 59.956 | 33/90 | 1/90 | 1623 | 0.36 | 0.0 |
| Memory | B | 14.086 | 27.869 | 10/90 | 0/90 | 2137 | 0.38 | 10.0 |
| Memory | C | 8.494 | 53.688 | 21/90 | 0/90 | 2154 | 0.16 | 0.0 |
| Memory | D | 16.854 | 30.041 | 12/90 | 0/90 | 1793 | 0.35 | 20.0 |
| I/O | A | 1.758 | 2.719 | 0/90 | 0/90 | 4633 | 1.89 | 0.0 |
| I/O | B | 3.374 | 9.692 | 3/90 | 0/90 | 4450 | 6.10 | 30.0 |
| I/O | C | 1.717 | 5.386 | 1/90 | 0/90 | 4978 | 1.74 | 0.0 |
| I/O | D | 2.147 | 3.580 | 0/90 | 0/90 | 4146 | 2.40 | 20.0 |

## Paired outcomes

A is the contended starting point, B adds observation, C uses a fixed setting and D uses pressure with missed deadlines. Each tuple follows block order. Values below zero indicate faster service in the first arm. Peer retention above 100% means the second process finished more jobs in the candidate arm.

| Resource | Pair | Change in p95 by block (%) | Peer retention by block (%) | Pilot budget |
|---|---|---|---|---|
| CPU | B-A | 37.16 / 1.28 / 0.25 | 75.1 / 99.55 / 103.91 | Context |
| CPU | C-B | -25.68 / -6.58 / -12.96 | 117.93 / 97.79 / 95.58 | Met |
| CPU | D-B | 14.62 / 2.75 / 2.23 | 113.41 / 100.71 / 98.23 | Missed |
| CPU | D-C | 54.22 / 9.99 / 17.46 | 96.17 / 102.99 / 102.78 | Context |
| Memory | B-A | -53.52 / -55.45 / -2.31 | 122.39 / 274.04 / 138.51 | Context |
| Memory | C-B | 138.16 / 21.14 / 93.36 | 100.8 / 142.18 / 43.55 | Missed |
| Memory | D-B | 7.79 / -8.65 / 41.22 | 78.29 / 107.69 / 79.76 | Missed |
| Memory | D-C | -54.74 / -24.6 / -26.97 | 77.67 / 75.74 / 183.15 | Context |
| I/O | B-A | 935.88 / 77.12 / 125.4 | 62.38 / 99.67 / 94.38 | Context |
| I/O | C-B | -77.06 / -45.39 / -44.43 | 174.64 / 98.69 / 111.87 | Met |
| I/O | D-B | -91.77 / 264.06 / -63.06 | 143.46 / 80.21 / 109.35 | Met |
| I/O | D-C | -64.12 / 566.65 / -33.53 | 82.15 / 81.28 / 97.75 | Context |

## Variation across boots

The earlier matrix returned the study pass marker and later failed a Python dependency import during the separate test suite. We show its estimates for sensitivity and use the completed boot for the budget decision. The seed and virtual host were shared. Each cell gives the median paired p95 change in percent.

| Resource | Earlier C vs B | Completed C vs B | Earlier D vs B | Completed D vs B |
|---|---:|---:|---:|---:|
| CPU | -10.86 | -12.96 | 4.46 | 2.75 |
| Memory | 9.23 | 93.36 | -30.94 | 7.79 |
| I/O | 31.79 | -45.39 | 1.33 | -63.06 |

## Prior-window diagnostic

These counts use the next scheduled work window in A and B. Busy uses foreground CPU at 90%, pressure uses matching PSI at 1%, progress uses at least two late-to-budget responses per prior window, and combined requires progress and pressure. The outcome is eight or more misses in 30 requests. The experiment has no independently labeled root causes.

| Resource | Method | True positives | False positives | True negatives | False negatives |
|---|---|---:|---:|---:|---:|
| CPU | busy | 0 | 0 | 6 | 0 |
| CPU | pressure | 0 | 6 | 0 | 0 |
| CPU | progress | 0 | 0 | 6 | 0 |
| CPU | combined | 0 | 0 | 6 | 0 |
| Memory | busy | 0 | 0 | 4 | 2 |
| Memory | pressure | 0 | 0 | 4 | 2 |
| Memory | progress | 0 | 1 | 3 | 2 |
| Memory | combined | 0 | 0 | 4 | 2 |
| I/O | busy | 0 | 0 | 6 | 0 |
| I/O | pressure | 0 | 6 | 0 | 0 |
| I/O | progress | 0 | 0 | 6 | 0 |
| I/O | combined | 0 | 0 | 6 | 0 |

## Controls and recovery under load

F requests a lease and damages one event after setting readback. Rows with diagnostic delay add 35 ms to each request. A true gate on these controls gives a reason to check application behavior before acting.

| Workload | Diagnostic | Gate | Applied | Setting | Restored | p95 ms | Misses / 30 |
|---|---|---|---|---|---|---:|---:|
| CPU | solo | False | False | 100 | 100 | 5.003 | 0 |
| CPU | delay | True | False | 100 | 100 | 45.165 | 30 |
| CPU | F | False | True | 150 | 100 | 7.259 | 0 |
| Memory | solo | False | False | 67108864 | 67108864 | 21.886 | 1 |
| Memory | delay | False | False | 67108864 | 67108864 | 108.666 | 30 |
| Memory | F | False | True | 134217728 | 67108864 | 13.873 | 1 |
| I/O | solo | False | False | 100 | 100 | 3.576 | 0 |
| I/O | delay | True | False | 100 | 100 | 41.085 | 30 |
| I/O | F | False | True | 150 | 100 | 4.149 | 0 |

## Sleeping-target rollback

Elapsed starts at the first observed candidate readback. Revocation lag starts when the harness observes permit withdrawal. Polling is approximately every 25 ms. Each case ends with the original setting and a clear pending journal.

| Control | Condition | Before | Applied | Restored | Elapsed ms | Revocation lag ms |
|---|---|---:|---:|---:|---:|---:|
| cpu.weight | Expiry | 100 | 150 | 100 | 2010.8 | - |
| cpu.weight | Audit | 100 | 150 | 100 | 408.5 | 25.5 |
| memory.high | Expiry | max | 134217728 | max | 2004.1 | - |
| memory.high | Audit | max | 134217728 | max | 409.9 | 40.7 |
| io.weight | Expiry | 100 | 150 | 100 | 2003.8 | - |
| io.weight | Audit | 100 | 150 | 100 | 407.4 | 77.3 |
