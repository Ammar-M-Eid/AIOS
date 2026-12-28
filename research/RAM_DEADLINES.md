# RAM deadlines with a burst-scoped workspace

The revised worker missed **120 of 810 deadlines**, down from 235 in the previous reserved study. It kept **at least 90.43% of background copies in all nine pairs** against observation. Its lowest share against the concurrent lease-only controller was 96.21%. Median paired p95 fell 97.96% against observation. The study passed every predeclared threshold.

[All counts](ram-window/deadline/summary.json) · [Protocol](RAM_WINDOW_PLAN.md) · [Boot 1](ram-window/deadline/boot-1.txt) · [Boot 2](ram-window/deadline/boot-2.txt) · [Boot 3](ram-window/deadline/boot-3.txt) · [Prior results](RAM_RESERVED_RESULTS.md)

## What changed

The worker missed 115 fewer deadlines than in the earlier series, a 48.9% reduction. During the new trial the previous controller missed 446 deadlines and observation missed 751. Gate admissions varied. In the four blocks where both controllers admitted, R missed 55 of 360 and D missed 97 of 360. This descriptive subset includes the 47-miss regression. The primary comparison counts all nine blocks.

## Engineering decision

On the previous reserved profile, 204 of 235 misses exceeded 25 ms inside the foreground job itself. The worker created and discarded a new 4 MiB mapping for each of three reads per response. The follow-up tested amortizing that allocation cost within one scored burst. The previous allocation strategy stays in the two eight-request histories that feed the pressure rule. The action still requires two consecutive windows with memory stalls of at least 0.1%, positive high-event deltas and at least two active misses across both histories.

Only the enrolled guest worker cooperated. After the Rust actuator verified a 64 to 160 MiB memory.high lease, the foreground reused a 4 MiB mapping across the scheduled burst. Ordinary service stays in observation mode. Reuse begins on the first due response and release is charged to the last. All arms read and hash 1,080 MiB per 90 responses in a rotating 96 MiB region. Each arrival is 50 ms apart. The score counts responses finishing over 25 ms from planned arrival, including queueing. Each p95 uses rank 86 of 90. Decision and readiness precede the schedule and are measured separately. R decision time across admissions and abstentions spanned 0.04 to 281.67 ms.

B observes at 64 MiB with all monitors active. D asks for the previous six-second lease. R asks for the same lease and the enrolled synthetic worker reuses its mapping after verified application. B, D and abstaining R each use 270 mappings. Every admitted R uses one. The [replay](../tools/vmware/deadlines.py) checks the number of mappings and the SHA-256 digest over 270 digests against the expected blank disk. This catches a changed result or missing part. Identical zero-filled slots cannot prove offset order. Review the [worker loop](../tools/vmware/study.py) for offset rotation. The background worker continuously copies 4 MiB chunks for the full 4.5 seconds with no cap.

## All nine randomized blocks

Triples use B / D / R order. The execution column gives actual launch order. Applied lists each successful treatment. R applied in 8/9 blocks and D applied in 5/9. Every abstention counts. The separate forced watchdog case F has no performance vote.

| Boot.block | Execution | Applied | Misses | Full p95 ms | Peer copies | R/B | R/D |
|---|---|---|---:|---:|---:|---:|---:|
| 1.1 | DRB | DR | 90 / 63 / 0 | 2191.123 / 97.214 / 17.258 | 6,634 / 8,500 / 8,998 | 135.63% | 105.86% |
| 1.2 | DBR | DR | 90 / 10 / 0 | 1521.549 / 30.732 / 16.291 | 8,620 / 7,645 / 8,984 | 104.22% | 117.52% |
| 1.3 | BDR | R | 83 / 84 / 0 | 947.182 / 642.196 / 19.336 | 6,926 / 8,625 / 8,457 | 122.11% | 98.05% |
| 2.1 | RDB | DR | 90 / 4 / 47 | 2194.097 / 24.827 / 68.197 | 6,403 / 8,330 / 8,066 | 125.97% | 96.83% |
| 2.2 | RBD | R | 90 / 90 / 1 | 1519.976 / 1014.54 / 15.24 | 7,124 / 6,585 / 8,529 | 119.72% | 129.52% |
| 2.3 | DRB | D | 75 / 2 / 61 | 394.469 / 22.145 / 420.492 | 7,553 / 8,310 / 7,995 | 105.85% | 96.21% |
| 3.1 | BRD | DR | 90 / 20 / 8 | 2219.073 / 35.236 / 61.667 | 8,058 / 6,343 / 7,287 | 90.43% | 114.88% |
| 3.2 | RBD | R | 90 / 90 / 0 | 1573.153 / 1022.65 / 15.612 | 8,281 / 6,309 / 8,528 | 102.98% | 135.17% |
| 3.3 | DRB | R | 53 / 83 / 3 | 67.045 / 589.162 / 22.042 | 6,044 / 5,230 / 7,139 | 118.12% | 136.50% |

The weakest R/B block was 3.1. It needed 6,447 copies. R completed 7,287. The integer test is 5R >= 4B in each block. Concurrent R/D cleared that floor in 9/9 blocks with a minimum of 96.21%. A ratio above 100% means the peer completed more work. Its denominator measures a different run in the same block.

R had fewer misses than D in 7 blocks, more in 2 and the same count in 0. The median of the nine full p95 values was 1521.549 ms for B, 97.214 ms for D and 19.336 ms for R. Median paired R/B changes by guest were -98.93%, -96.89%, -97.22%. The overall p95 criterion requires at least a 10% reduction and a negative median on each guest. 8/9 individual p95 comparisons improved against B.

The first admission window had B 27/72, D 18/72, R 17/72 misses. For the first 30 scored responses the median block p95 was B 634.305 ms, D 119.845 ms, R 19.896 ms. The frozen guest exported that percentile and the full-window count. Exact first-30 miss counts are unavailable. Active times alone exceeded budget in 115 R requests. 53 R completions exceeded 100 ms.

Boot 2 block 3 recorded one active miss across two histories in R. The gate abstained. R missed 61 deadlines and its p95 reached 420.492 ms. D admitted and missed two. In boot 2 block 1 R admitted but missed 47 deadlines against four in D. These observations show sensitivity to eligibility and run conditions. The randomized comparison measures the full decision including abstentions. Admission was independent per arm, so this experiment cannot attribute all differences to the reusable mapping.

## Restoration and reproducibility

All 18 CPU, memory and disk expiry and audit tests restored their original settings and cleared their journals. Three loaded RAM audit failures restored memory.high in 916.72 to 1019.09 ms from observed application. The observed permit-loss interval to restoration was 25.48 to 101.25 ms. Baseline expiry spanned 1986.20 to 2031.10 ms. Baseline fault restoration took 308.50 to 611.70 ms. All 13 admitted D/R cases read 160 MiB at burst end and returned to 64 MiB in 6004.99 to 6063.39 ms. Every F read 64 MiB by burst end. The worker can finish its private workspace after permit loss while the actor rolls the limit back. All 30 rows recorded zero OOMs.

Three sequential disposable VMware boots on one physical host ran Ubuntu 26.10, Linux 7.3.0-9-generic, two vCPUs and 3072 MiB with no NIC. The guest kernel confirmed isolated and nohz_full on CPU 1. CPU 0 held the foreground and monitors. Each boot passed 31 Python and nine Rust cases. The launcher used the local Ubuntu image and the workload sources in a0541d4. Its SHA-256 was 3f4c06ba8731f5ddb4405eed4a9395fe3bc664613c2bcd73c6639a33d4dc78a6. Each seed derives from the fresh boot. Randomized blocks share a guest and host, so the effective replication is three launches. The prior 235 count supplies historical context. Use concurrent D to judge this series. The evidence applies to this cooperative lab workload.

Follow [the isolated build instructions](../tools/vmware/README.md). Replay needs only Python and the repository. Compare printed JSON against the saved summary.

    python3 -B -m tools.vmware.deadlines research/ram-window/deadline/boot-(1, 2, 3).txt
    python3 -B -m unittest tools.vmware.test_deadlines
