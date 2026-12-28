# RAM deadlines and competing work on Ubuntu 26.10

The cooperating worker missed **25 of 810 deadlines**, down 79.2% from 120. On fresh boot 2, blocks 1 and 3 had 4 and 2 misses. The archived blocks had 47 and 61. The previous controller missed 8 and 4 in the new matched runs.

Background work stayed above 80% in every comparison. The weakest result retained **128.09% of observation** and **124.12% of the previous controller**, measured as completed 4 MiB assignments. These figures include the enrolled peer's change to how it performs each write.

[Three-page handout](ram-window/RAM-tail.pdf) · [Protocol](RAM_WINDOW_PLAN.md) · [All trial counts](ram-window/split/summary.json) · [Failed pilot](ram-window/tail/summary.json) · [Earlier 120](RAM_DEADLINES.md)

## Why the prior boot 2 needs two checks

The historical [guest 2](ram-window/deadline/boot-2.txt) stays intact. In block 1 the previous worker received a lease, yet 47 responses ran late, 45 exceeded budget during service and maximum queue delay reached 103.739 ms. The response interval added zero high events and reported zero memory PSI. A larger memory threshold alone has weak support here. That archive lacks per-job clocks. Today the [worker](../tools/vmware/study.py) records due-relative issue, completion, active elapsed and thread CPU for all requests. Elapsed time outside thread execution may include waits and scheduling. The counters cannot attribute it to any specific host process.

In block 3 the prior rule declined and the worker missed 61. Each eight-request history had cgroup memory stalls (0.523% and 0.437%), fresh high events (69 and 79) and a p95 above 20 ms (23.48 and 25.703 ms). One active miss fell short of the prior two. The [opt-in RAM rule](../gp1_demo/pressure_gate.py) accepts one when both histories reach 20 ms, both stall fractions reach 0.1% and each history increments high. Timing alone grants nothing. CPU and disk keep their original gates. [Regression checks](../tools/vmware/test_tail.py) pin both histories and reject missing, reset or inconsistent inputs. The original boot still scores 47 and 61. New block identifiers reflect different random orders and seeds.

## Decision and useful work

The full-window score improved, with most residual risk at startup. The first 30 arrivals of each block accounted for **22 of T’s 25 misses**. In 3.1 and 3.2, T p95 was 46.323 ms and 52.754 ms. Those blocks remain over the 25 ms target. No scored T response exceeded 100 ms.

The candidate is a joint workload and controller change. The extra admission rule matched the old inputs in a regression test. It did not change the foreground decision in the nine final measured T trials. The lower count cannot be credited to that rule alone. The final T worker shares a guest vCPU with the peer, which accepts a different destination representation. Useful work is measured directly. A node that cannot enroll either application should retain observation mode.

T is the updated worker, R is the prior controller with single-buffer reuse, and B is observation with matched measurement. Each arm ran uncapped at one point per block. Over the 810 requests T met 785 requests within 25 ms (96.91%). We scored all nine ordered blocks from three boots. The historical miss rate was 14.81%. The contemporaneous R rate was 27.90%. Counts from the three treatments remain separate.

The two unsuccessful profiles had different failures. The first reduced the total to 87, but failed the per-pair copy floor. The next preserved copies and missed 174 deadlines. The follow-up kept the direct destination and changed only the enrolled checksum path and its timing checks within T. It has an extra application thread. Across the randomized controls, the RAM limit, sample windows, work proofs and peer placement remain comparable within each schedule.

## Two-lane confirmation

Two eight-request histories still require RAM pressure and high events. A single active miss now qualifies in the lab when both histories also reach 20 ms p95. Only a verified lease enables the two process-local 4 MiB work areas. One helper hashes the second of three 4 MiB reads. The peer writes the same data into a fixed-size view and verifies the 96 MiB destination after timing. B observes with full instrumentation. R runs the prior pressure gate with one foreground mapping on admission. T uses the expanded gate with an enrolled checksum helper and a cooperating background loop. The lab enrolls both workers up front. A lease denial leaves memory.high at 64 MiB and keeps 270 foreground mappings. Every admitted R and T burst raises the threshold to 160 MiB for six seconds. The actor alone can write the setting. The background worker has a separate opt-in with no cgroup privileges.

Every arm reads and checksums the same 270 parts of 4 MiB in each burst. The background worker rotates over the same 24 slots on guest CPU 1. It uses whole bytearray slices in B and R and a fixed memoryview in T. Both copy 4 MiB per job. Before scoring the histories write zeros. All measured loops write byte 0x5A. Every arm checks that all 96 MiB have that value after the loop exits. The count increments after assignment. A copy begun just before cutoff may finish after it. Removing one copy from T gives a worst ratio of 124.11% across both references. Final contents check coverage, while the loop and accounting establish repetition. The count measures useful payload and excludes temporary copies.


### Work and CPU placement

In reference arms B and R the enrolled primary runs on guest CPU 0 and the uncapped peer runs on guest CPU 1. The guest operator still removes CPU 1 from general load balancing, offloads callbacks and directs ordinary interrupts to CPU 0. **CPU 1 is shared during an admitted T burst.** The cooperating foreground process uses one extra thread there to verify its middle 4 MiB chunk. The main thread verifies chunks one and three on CPU 0. Each reads into its own buffer inside the same foreground cgroup. The main thread waits for the middle result before combining all three checksums in their original order. The scheduled cost includes import, creation, allocation, first use, waiting and teardown. No speculative reads, omitted hashes, relaxed threshold or additional vCPU enters the comparison.

Helper lifetime is local to the enrolled process. The loaded fault restores memory.high under load. The foreground still owns its local buffers and completes the validated requests. The peer program opts into its destination view independently, and that ordinary process-local optimization is possible even when the lease is declined. The only cgroup change under study is memory.high.

A late response finishes over 25 ms after scheduled release. We use the full 90 responses per block and arm. An early miss is one of the first 30 arrivals. Every job stays in the denominator, including late issuance, admission refusal, first allocation and teardown. The raw records show relative timings, peer counts, control readbacks and synthetic workload fingerprints. The proof checks each of the 270 scratch reads per burst through a digest of the ordered SHA-256 results. All disk slots read as zero, so offset order also depends on the audited source. Median p95 represents nine individual p95 values. The paired percentage compares the two measured p95 values within each block before taking the median.

| Boot.block | Order | R applied | T applied | Misses B/R/T | Early T | T p95 ms | Copies B/R/T | T/B | T/R |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 1.1 | BRT | yes | yes | 90 / 50 / 2 | 2 | 11.957 | 3,995 / 4,705 / 9,768 | 244.51% | 207.61% |
| 1.2 | BTR | yes | yes | 89 / 1 / 2 | 2 | 12.251 | 5,903 / 5,973 / 9,786 | 165.78% | 163.84% |
| 1.3 | BRT | yes | yes | 90 / 78 / 1 | 1 | 14.943 | 5,421 / 1,674 / 9,304 | 171.63% | 555.79% |
| 2.1 | BRT | yes | yes | 90 / 8 / 4 | 2 | 24.375 | 6,026 / 6,352 / 8,552 | 141.92% | 134.63% |
| 2.2 | BTR | yes | yes | 90 / 0 / 2 | 1 | 17.552 | 6,375 / 6,579 / 8,166 | 128.09% | 124.12% |
| 2.3 | RBT | yes | yes | 67 / 4 / 2 | 2 | 13.885 | 5,724 / 5,396 / 10,184 | 177.92% | 188.73% |
| 3.1 | BTR | yes | yes | 90 / 1 / 6 | 6 | 46.323 | 6,074 / 5,144 / 10,353 | 170.45% | 201.26% |
| 3.2 | BTR | no | yes | 90 / 83 / 5 | 5 | 52.754 | 6,238 / 5,231 / 9,400 | 150.69% | 179.70% |
| 3.3 | RTB | yes | yes | 65 / 1 / 1 | 1 | 15.033 | 5,670 / 5,489 / 10,402 | 183.46% | 189.51% |

The full scheduled totals were B 761, R 226, T 25 misses out of 810 per arm. The first 30 releases in each scored burst contributed B 225, R 86, T 22 out of 270. Service wall time alone exceeded 25 ms in B 761, R 207, T 23 responses. Completion exceeded 100 ms in B 709, R 89, T 0 responses. The full-window p95 changes by boot were -99.37%, -98.88%, -96.53%. The median paired change was -98.88% against observation. Each p95 uses rank 86/90. All schedules use the original 50 ms arrivals.

The 80% test passed in 9 of nine T/B and 9 of nine T/R pairs. The corresponding worst ratios were 128.09% and 124.12%. This series **passed** the full protocol.

Peer copies in the weakest B comparison were 8,166 versus 6,375 in 2.2. The weakest R comparison had 8,166 versus 6,579 in 2.2. The integer check uses 5 times the candidate count against 4 times each reference count separately. Ratios can exceed 100% because the workers run without a cap. These figures describe completed work for this peer implementation. Its extra speed can change contention for the foreground.

T admitted 9/9 windows. The previous rule also admitted all nine final T histories. The worst block was 3.1 with 6 misses. Median block p95 was 15.033 ms for T and 23.789 ms for R. The one-miss case is verified by archival replay. It did not trigger in the final cohort. In 8 blocks where both controllers applied, T missed 20 and R missed 143. Blocks with more misses in T than R were 1.2 (2 vs 1), 2.2 (2 vs 0), 3.1 (6 vs 1). Median thread time per block ranged from 5.88 to 8.60 ms. The worst T queue delay was 47.763 ms. Decision time ranged from 177.02 to 291.84 ms before the first release. The primary thread CPU excludes helper execution. The experiment counts all bursts and measures the combined controller and cooperating workers.

## Direct destination without the helper

This comparison returned to one lease-scoped workspace under the revised gate and changed the enrolled peer to a writable view. It retained at least 80% in every comparison. It missed **174 of 810** deadlines and failed the 120 target. Two admitted bursts accounted for 152 misses. Guest 2 block 1 missed 74 and guest 3 block 1 missed 78. Both recorded zero scored high events and zero measured memory PSI. In the former, median wall service took 36.162 ms while the foreground thread used 14.788 ms at the median. A lease alone left substantial variability. The matched baseline R also struggled in both blocks.

| Boot.block | Order | R applied | T applied | Misses B/R/T | Early T | T p95 ms | Copies B/R/T | T/B | T/R |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 1.1 | RBT | yes | yes | 90 / 79 / 7 | 7 | 59.447 | 4,483 / 4,160 / 9,621 | 214.61% | 231.27% |
| 1.2 | BRT | yes | yes | 90 / 5 / 1 | 1 | 21.765 | 4,734 / 5,145 / 9,627 | 203.36% | 187.11% |
| 1.3 | BRT | yes | yes | 90 / 1 / 0 | 0 | 19.314 | 5,794 / 5,780 / 9,939 | 171.54% | 171.96% |
| 2.1 | RTB | yes | yes | 90 / 55 / 74 | 24 | 50.614 | 5,676 / 5,327 / 8,847 | 155.87% | 166.08% |
| 2.2 | RBT | yes | yes | 90 / 1 / 1 | 1 | 18.582 | 5,979 / 6,103 / 10,623 | 177.67% | 174.06% |
| 2.3 | RTB | yes | yes | 85 / 0 / 8 | 7 | 29.249 | 3,825 / 6,251 / 8,800 | 230.07% | 140.78% |
| 3.1 | TRB | yes | yes | 90 / 68 / 78 | 25 | 196.333 | 5,753 / 5,129 / 7,756 | 134.82% | 151.22% |
| 3.2 | RTB | yes | yes | 90 / 1 / 5 | 2 | 25.863 | 5,903 / 5,625 / 9,417 | 159.53% | 167.41% |
| 3.3 | RTB | yes | yes | 79 / 11 / 0 | 0 | 17.157 | 5,018 / 5,130 / 10,732 | 213.87% | 209.20% |

The full scheduled totals were B 794, R 221, T 174 misses out of 810 per arm. The first 30 releases in each scored burst contributed B 254, R 77, T 67 out of 270. Service wall time alone exceeded 25 ms in B 793, R 208, T 169 responses. Completion exceeded 100 ms in B 762, R 26, T 16 responses. The full-window p95 changes by boot were -98.68%, -97.70%, -98.09%. The median paired change was -98.09% against observation. Each p95 uses rank 86/90. All schedules use the original 50 ms arrivals.

The 80% test passed in 9 of nine T/B and 9 of nine T/R pairs. The corresponding worst ratios were 134.82% and 140.78%. This series **failed** the full protocol.

## First candidate and failed floor

The initial private mapping missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. All three launches remain in the record. The gate was identical to the follow-up. The foreground requested a private mapping with a huge-page hint. The original competing worker kept its original copy loop. In block 1.2 the peer completed 6,253 jobs against 8,117 under observation. The private mapping did not meet the fixed background requirement. All three boots continued in order using the same launcher. These blocks receive their own verdict. System pressure and timing varied. The three series changed the mapping, peer path and helper so a between-series subtraction cannot establish causality.

| Boot.block | Order | R applied | T applied | Misses B/R/T | Early T | T p95 ms | Copies B/R/T | T/B | T/R |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 1.1 | TBR | yes | yes | 90 / 1 / 11 | 10 | 149.425 | 7,192 / 7,572 / 7,196 | 100.06% | 95.03% |
| 1.2 | RBT | yes | yes | 90 / 2 / 6 | 4 | 27.422 | 8,117 / 6,955 / 6,253 | 77.04% | 89.91% |
| 1.3 | BTR | yes | yes | 82 / 1 / 12 | 1 | 39.752 | 5,659 / 8,001 / 6,066 | 107.19% | 75.82% |
| 2.1 | BRT | yes | yes | 90 / 21 / 7 | 7 | 31.607 | 7,368 / 6,542 / 8,100 | 109.93% | 123.82% |
| 2.2 | RBT | yes | yes | 90 / 2 / 1 | 1 | 15.530 | 7,236 / 8,132 / 8,643 | 119.44% | 106.28% |
| 2.3 | BRT | no | yes | 90 / 87 / 16 | 5 | 42.713 | 7,886 / 8,361 / 3,879 | 49.19% | 46.39% |
| 3.1 | RBT | yes | yes | 90 / 50 / 13 | 8 | 90.866 | 8,181 / 8,059 / 7,716 | 94.32% | 95.74% |
| 3.2 | RBT | yes | yes | 90 / 1 / 8 | 1 | 30.778 | 7,488 / 8,028 / 6,515 | 87.01% | 81.15% |
| 3.3 | BTR | yes | yes | 90 / 1 / 13 | 13 | 51.903 | 7,675 / 7,796 / 6,568 | 85.58% | 84.25% |

The full scheduled totals were B 802, R 166, T 87 misses out of 810 per arm. The first 30 releases in each scored burst contributed B 262, R 64, T 50 out of 270. Service wall time alone exceeded 25 ms in B 801, R 153, T 72 responses. Completion exceeded 100 ms in B 761, R 96, T 10 responses. The full-window p95 changes by boot were -95.34%, -98.43%, -95.76%. The median paired change was -96.46% against observation. Each p95 uses rank 86/90. All schedules use the original 50 ms arrivals.

The 80% test passed in 7 of nine T/B and 7 of nine T/R pairs. The corresponding worst ratios were 49.19% and 46.39%. This series **failed** the full protocol.

## Measured boot 2 follow-up

The original 47 and 61 affected two bursts on the same guest. In the new boot 2, blocks 1 and 3 respectively recorded 4 and 2 misses. Concurrent R missed 8 and 4. The changed order and workload cooperation prevent matching these new requests to the old ones. The historical admission case is a policy replay. The loaded case is a response-time test. Host scheduling can still delay any cooperating worker.

The worst block was 3.1. Blocks where T missed at least 47 deadlines were none. The difference was 201 fewer misses than concurrent R and 95 fewer than the 120 series. The historical relative decrease was 79.2%. The foreground clock includes elapsed waits for the helper. Its per-thread CPU readings count only the primary. [The JSON](ram-window/split/summary.json) gives the helper's separate CPU time per burst. Total helper CPU across scored T bursts was 3062.17 ms.

### Timing and comparability

Guest CPU 1 ran the background workload for the original 4.5 seconds. The worker created its writable view inside that schedule. The request helper ran for part of that same interval. Comparing T jobs to B and R checks useful work in the cooperating loop. A memoryview write can avoid an intermediate allocation. It can increase useful copies even with less exclusive CPU time. No scheduler weight was added to either worker. The study cannot identify the causal effect of the helper independently from layout, enrollment and run conditions, or predict production fairness for an arbitrary application.

## Integrity and recovery

Across nine fresh Ubuntu 26.10 launches, all 54 CPU, RAM and disk checks and nine loaded RAM faults restored their controls. The longest loaded rollback was 1023.21 ms from application. Each guest passed 31 Python and nine Rust actuator tests. The pilot restored loaded memory in 908.94 to 996.05 ms. The direct peer restored in 899.69 to 1018.21 ms. The two-lane configuration took 914.92 to 1023.21 ms from readback and 25.49 to 78.32 ms from observed permit loss. All 17 admitted R/T bursts in the follow-up retained their readback through request 90 and restored in 6002.75 to 6088.23 ms. On all nine forced faults the original setting was present at the end of the burst. The worker releases its own mapping independently of permit recovery. No OOM event occurred. Operator enrollment, process identity, permit freshness, actuator bounds, readback, restart and audit checks still apply. The display is read-only.

Each guest had two vCPUs and 3072 MiB RAM, one fresh 512 MiB disposable disk and no network. VMware used the existing Ubuntu 26.10 image on one physical host. The guest reported isolated and nohz_full on vCPU 1. Each seed derives from its own guest boot. The three blocks per guest share the same scheduler. The enrolled background worker must support direct destination writes. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

| Series | Frozen source | Launches | Rebuilt record |
|---|---|---|---|
| Tail | 54cf8f8 | [1](ram-window/tail/boot-1.txt), [2](ram-window/tail/boot-2.txt), [3](ram-window/tail/boot-3.txt) | [Pilot JSON](ram-window/tail/summary.json) |
| Direct | c4ec4a0 | [1](ram-window/direct/boot-1.txt), [2](ram-window/direct/boot-2.txt), [3](ram-window/direct/boot-3.txt) | [Direct JSON](ram-window/direct/summary.json) |
| Split | 00ef763 | [1](ram-window/split/boot-1.txt), [2](ram-window/split/boot-2.txt), [3](ram-window/split/boot-3.txt) | [Split JSON](ram-window/split/summary.json) |

Follow the [VM workflow](../tools/vmware/README.md) to build the three guest images separately. The three launchers had SHA-256 d2b840bfe62d5887b5811ed1675093e9dd2eaac07ca0daf0a4232631c00c8d51, 11cecb69b0120b0860ce43f02b5caab2a8c682d2643dd97d9a3e4f5a33fb29c0 and 7018156b0aefa21aa6d7715d141a21becc0527cd66d4b1b628942b34b0f30864, respectively. The allowlisted logs contain relative synthetic timings and counters. The [replay](../tools/vmware/tail.py) checks the expected blank-disk digest, admission history, placement, mapping counts, guest tests, recovery, and score. Use Bash and Python 3.11 or later from the repository root.

    python3 -B -m tools.vmware.tail research/ram-window/tail/boot-{1,2,3}.txt
    python3 -B -m tools.vmware.tail --direct-peer research/ram-window/direct/boot-{1,2,3}.txt
    python3 -B -m tools.vmware.tail --direct-peer --split-checks research/ram-window/split/boot-{1,2,3}.txt
    python3 -B -m unittest tools.vmware.test_tail
    python3 -B -m tools.vmware.tail_report

The PDF command uses ReportLab. The three printed JSON objects must match their respective tracked summaries. Historical comparisons with 120 and 235 use earlier separate schedules. Concurrent R supplies the in-block control.
