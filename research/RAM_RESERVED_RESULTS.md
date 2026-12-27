# RAM tail latency with a reserved guest CPU

**With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test.**

The admission rule triggered in 9/9 comparisons. The revised arm missed 235 of 810 deadlines compared with 777 in observation. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed.

[Two-page results](ram-window/reserved/RAM-window.pdf) · [Frozen design and pilot correction](RAM_WINDOW_PLAN.md) · [All pairs](ram-window/reserved/summary.json) · [Replay](ram-window/README.md) · [Previous study](MATCHED_RESULTS.md)

## Why change the actuator?

The [previous 12 MiB experiment](RECLAIM_CHECK.md) caught all three positive histories. A two-second change to 128 MiB lowered early latency but raised the p95 across all 90 arrivals. That setting left little headroom for a 32 MiB resident foreground allocation, a rotating 96 MiB file cache and the additional read buffers. The previous lease lasted less than half of the 4.5-second workload.

We kept the [pressure rule](../gp1_demo/pressure_gate.py). Two prior groups of eight requests each must show an increase in local high events and at least 0.1% memory PSI some. At least two requests across those groups must spend over 25 ms on actual service. The [lab actor](../actuator/src/main.rs) now admits a single 160 MiB memory.high setting for a nominal six seconds from a verified 64 MiB starting point. Its ordinary profile still uses two seconds. The study tests the two changes together. It cannot attribute a specific fraction of the improvement to each.

The kernel throttles work under pressure above memory.high. A higher boundary can let the foreground keep more resident pages. It can also reduce headroom for the competitor. The experiment uses a separate group for each worker and gives the peer a continuous 96 MiB rotating copy job. It counts completed 4 MiB copies in the same scheduled 4.5 seconds. This follows the latency and useful-work trade-off in [Heracles](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/). [Linux memory controller](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [Kernel PSI accounting](https://docs.kernel.org/accounting/psi.html)

## Why test kernel reservation?

The job counts ruled out the first two settings for general use. The first study identified the lease extension and larger setting as candidates for a full 4.5-second window. Affinity alone left guest services eligible on the competing vCPU. The final enrollment put the background copy job on guest CPU 1, the foreground and monitoring processes on CPU 0, and reduced scheduler and interrupt work on CPU 1 during boot. We used the same guest enrollment on B and D. Only the RAM decision varied within each pair.

| Guest scheduling | Fresh boots | Median paired change | Minimum competing jobs | Pairs over floor | Result |
|---|---:|---:|---:|---:|---|
| [Default](RAM_WINDOW_RESULTS.md) | 3 | -94.04% | 65.30% | 8/9 | Failed |
| [Distinct CPUs](RAM_PEER_RESULTS.md) | 3 | -95.56% | 77.97% | 8/9 | Failed |
| Reserved peer CPU | 3 | -96.69% | 81.34% | 9/9 | Passed |

All three used the same RAM control and competing job. The placement runs are separate checks. Comparing unpaired minima across chronologically different series cannot identify the scheduling change as the sole cause. We checked all nine rows for satisfaction of the 80% rule and computed the median at the pair level. The critical background comparison in boot 1 block 3 used 8,593 jobs for observation and 6,990 for the controlled arm.

## Read the denominator first

The medians of the individual p95 values were 1,583.959 ms and 34.672 ms. We calculated the reported 96.69% reduction from the nine matched ratios. The competing loop completed 67,929 jobs under the revised setting and 69,569 jobs under observation. Each job copied 4 MiB. The least retained share determined acceptance. The all-job ratio has no vote in that decision. The median change with decision time charged to all scheduled responses was -81.20%.

In the three qualifying starts the loaded actor expiry checks included observed journal clearance after the original value returned. We measured 914.06 to 915.83 ms from readback to recovery after loaded audit failures. No changes went to host RAM settings.

## Guest enrollment and method

The guest command line selects isolcpus=domain,managed_irq,1 with irqaffinity=0, nohz_full=1 and rcu_nocbs=1. We required both Linux reads from /sys/devices/system/cpu/isolated and /sys/devices/system/cpu/nohz_full to equal 1. The trial stopped on any worker mask mismatch. During this RAM test the enrolled actuator can change only memory.high. The competing group is a synthetic memory-copy fixture. The foreground does real reads on the guest scratch disk. Linux may still process interrupts on CPU 1, including interrupts it cannot move. The host can interrupt either virtual CPU. [Kernel reference](https://docs.kernel.org/admin-guide/kernel-parameters.html) · [Profile tests](../tools/vmware/test_ram_window.py)

Three sequential boots on the same host used new live sessions, disks and boot order seeds. Both arms launched the same collector, watchdog and Rust socket actor. B observed at 64 MiB. D used the rule and the temporary profile. Each foreground job read and checksummed three 4 MiB regions. The actor verified every admitted setting before the first scheduled arrival. All calculations include both queues and the final responses that finished after the schedule ended. The p95 is the 86th response after sorting all 90 by elapsed time from the planned arrival.

| Boot.block | First | B p95 ms | D p95 ms | Paired change | B jobs | D jobs | Retained | Misses B / D |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1.1 | D | 2228.087 | 200.755 | -90.99% | 8,901 | 8,691 | 97.64% | 90 / 51 |
| 1.2 | B | 1583.959 | 19.777 | -98.75% | 8,689 | 8,845 | 101.80% | 90 / 2 |
| 1.3 | B | 1024.029 | 64.718 | -93.68% | 8,593 | 6,990 | 81.34% | 85 / 21 |
| 2.1 | D | 2331.404 | 361.549 | -84.49% | 7,025 | 5,966 | 84.92% | 90 / 82 |
| 2.2 | B | 1961.650 | 28.267 | -98.56% | 8,035 | 7,753 | 96.49% | 90 / 7 |
| 2.3 | B | 1247.952 | 52.646 | -95.78% | 5,093 | 5,514 | 108.27% | 87 / 50 |
| 3.1 | B | 2255.075 | 34.672 | -98.46% | 7,547 | 7,857 | 104.11% | 90 / 10 |
| 3.2 | B | 1574.656 | 26.483 | -98.32% | 7,729 | 8,246 | 106.69% | 90 / 8 |
| 3.3 | D | 730.222 | 24.138 | -96.69% | 7,957 | 8,067 | 101.38% | 65 / 4 |

We divided each D p95 by B within the same block. The median changes by boot were -93.68%, -95.78%, -98.32%. The median raw p95 was 1583.959 ms for B and 34.672 ms for D. Ratios use the original job counts. The 80% floor is checked by integer comparison before rounding. Peer ratios can exceed 100% when the competing worker completed more copies.

### What the counters say

B recorded a median 908 high events during the foreground burst. D recorded 0. The median of the first 30 responses' p95 changed from 656.054 ms to 34.665 ms. We scored the complete burst. Foreground peak usage during admitted cases reached 147.49 MiB. These figures describe a synthetic 12 MiB job and a synthetic peer on a particular host.

The readiness path took 76.86 to 304.66 ms from decision start to the burst call for admitted D trials. For a fixed-arrival sensitivity analysis, charge this delay to every response on the corresponding side. The median change becomes -81.20%. This includes the extra delay between decision and measurement. The first 16 requests used for admission are outside both estimates.

## Recovery outcomes

Each guest completed three ordinary expiry checks and three watchdog withdrawals against a sleeping worker, covering CPU, memory and I/O. Observed ordinary expiry took 1,992.10 to 2,042.70 ms. Injected audit faults restored the prior control in 380.00 to 511.20 ms from observed application and 25.30 to 76.40 ms from observed permit loss. Each control journal cleared.

Under contention the admitted actions took 6,002.19 to 6,083.73 ms from verified application to observed restoration and journal clearance. The trial harness checked the original value, applied setting, readback at the end of the workload, final restoration and audit outcome. Each loaded fault used a forced request with an audit change after application. This supplies a recovery check even when a gate abstains.

| Boot | Faulted lease to recovery, ms | Permit withdrawal to recovery, ms | Final value |
|---|---:|---:|---:|
| 1 | 914.06 | 0.21 | 64 MiB |
| 2 | 915.83 | 25.59 | 64 MiB |
| 3 | 914.71 | 25.49 | 64 MiB |

The watchdog withdrew all three permits and each actor verified the previous value and removed its pending record. Polling resolution and scheduler delays affect these times. A short permit gap can result from observing both transitions on one poll. Every retained guest reported zero foreground OOM events, 31 Python tests and eight Rust actuator tests. Loaded cases started at 64 MiB. The sleeping RAM control restored its original unlimited high threshold.

## Limits and stopping rule

We retained both earlier series and the engineering guest with a faulty restoration timer. The final test was frozen in [2a60976](RAM_WINDOW_PLAN.md) before launch. There is one physical host and a synthetic 12 MiB foreground request. Job ratios measure useful copy completions during the foreground schedule. Broader workloads may have more reclaim, CPU preemption or different working sets. A score above 80% does not enforce an instantaneous reserve on unfamiliar hardware. The browser remains read-only and the live profile stays disabled by default.

## Qualification history

The [failed pilot](ram-window/pilot.txt) measured one 40.0% background ratio. It also timed the loaded fault after the entire burst. That instrument failure prevented qualification. We kept the failed excerpt, corrected the clock and added a fixed startup interval before all scored pairs. The [plan](RAM_WINDOW_PLAN.md) describes that change. Its effects may matter as much as the profile. Guest restarts share a physical host. A busy host, another working set or a different kernel can change the paired effects. The trial covers rollback after audit failure. An external writer and an actuator crash during a lease remain open cases.

Keep ordinary operation in observation mode. Any new enrollment needs a separate memory budget and a workload-specific peer check. No request can lengthen the actor timer through its payload.
