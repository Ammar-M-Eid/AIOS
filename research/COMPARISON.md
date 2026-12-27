# Which conclusions survive comparison with published work?

**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](MATCHED_RESULTS.md) and [reproducible evidence](matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 workload results](WORKLOAD_RESULTS.md) cover 45 guest cases. A fixed CPU setting merits replication. The gate abstained in all nine paired policy trials. All three resources recovered under load after an audit fault.

The strongest result is cycle membership on a restricted graph. The weakest assumption is that a busy resource identifies a blocked application. All comparisons below refer to the [source register](SOURCES.md).

## 1. Pressure during CPU and I/O trials

We analyzed four complete local recordings [inventory](../documentation/gp1-final/DATA_EVIDENCE.md). Each resource has one control run and one stall run. The 501 rows include baseline, load and recovery. Both incomplete memory runs are excluded. A condition identifies the recording procedure. Neither condition establishes an independently observed deadlock.

For each active interval, the pilot asks how often a randomly chosen stall-run reading exceeds a control-run reading. Ties earn half credit. A score of 0.5 indicates equal rank on average. A score below 0.5 indicates reverse ordering. The score uses the direction “higher means more pressure” for every comparison. Run differences can drive this statistic even with a useless sensor.

| Resource and signal | Before load | Whole load | Early load | Late load | Late median control / stall (%) |
|---|---:|---:|---:|---:|---:|
| CPU busy | .556 | .500 | .500 | .500 | 100 / 100 |
| CPU PSI some, avg10 | .799 | .616 | .527 | .812 | 95.10 / 97.51 |
| CPU PSI some, interval | .716 | .714 | .648 | .754 | 96.90 / 99.48 |
| I/O runs, CPU busy | .606 | .791 | .799 | .755 | 2.00 / 3.94 |
| I/O PSI some, avg10 | 1.000 | .754 | .261 | 1.000 | 30.35 / 81.21 |
| I/O PSI some, interval | .511 | .591 | .208 | .783 | 13.28 / 87.57 |

**CPU.** CPU utilization saturated in both runs. The custom PSI interval had a higher full-load rank score than avg10. Its baseline score was already .716. The recordings cannot attribute the difference to the probe. Detect saturation from pressure and measure progress separately [1, 9].

**I/O.** The ten-second signal perfectly identified which recording a baseline point came from. Its ordering reversed during early load. The stall recording started with a higher median of 1.235% versus 0.01%. Comparing late values alone would hide this problem. CPU busy also ranked the I/O runs surprisingly well. A repeat with reversed run order and matched baseline conditions is essential before selecting a signal.

**Method.** We use two consecutive monotonic samples wholly inside the phase. Interval pressure in percent equals 100,000 times the change in cumulative microseconds divided by elapsed nanoseconds [1]. The pilot uses the recorded avg10 field and busy percentage. Load has 67/67 CPU and 68/66 I/O control/stall intervals. Early spans seconds 0–24 after load start. Late spans seconds 27–66 with 38 intervals per run. The observed probe times motivated these exploratory windows. Treat them as post hoc. Repeated seconds share run conditions and overlapping averages. The independent sample is one pair per resource. A row-wise confidence interval would misrepresent uncertainty. See [aggregate readings](pressure.json) and [calculation](pressure.py).

**Sensitivity check.** Five CPU intervals and four I/O intervals exceeded 100% on the derived short window. Maxima were 100.04029% and 100.20088%. We retained the raw ratios. Capping each interval at 100% moves the whole-load rank scores to .7149 and .5904. The interpretation holds under either convention. A follow-up should timestamp the PSI read itself to quantify sampling skew.

## 2. Circular waits

Tarjan's SCC algorithm needs linear time in vertices plus edges [2]. In the AIOS contract each waiting thread has at most one outgoing edge. Every nontrivial strongly connected component in such a graph is a directed cycle. Include singleton components only when they contain a self-edge. AIOS walks successors iteratively and uses ordered Rust maps and sets. Its map operations give an O((V+E) log V) comparison bound when identifiers have bounded length. That distinction matters when discussing scalability.

We compared cycle vertex sets from the Python-to-Rust interface with NetworkX 3.7 SCCs [3]. We enumerated all 625 four-node assignments with five options per node, including no wait. We added 50 seeded graphs at each of 16, 128 and 1,024 nodes. All **646 cyclic and 129 acyclic** inputs agreed. This checks membership in static synthetic snapshots, including self-waits, tails and separate cycles. It cannot measure missed instrumentation. The [two live scenarios](../documentation/gp1-final/TEST_REPORT.md) supply complementary evidence for ordinary locking and stale publications.

| Ring size | Median call (ms) | p95 (ms) |
|---:|---:|---:|
| 2 | 5.777 | 7.250 |
| 128 | 5.722 | 7.376 |
| 1,024 | 7.832 | 9.152 |

One warm-up and 101 calls per size on WSL2. Timing includes Python validation, launching the Rust process and parsing its output. It excludes graph construction, publication, sampling delay and the independent oracle. Each call used a synthetic timestamp. The [runner](graphs.py) checks the installed executable. [Recorded environment and results](graphs.json).

Pulse reported detection within three seconds for the scenarios in its paper, including pipes and semaphores [4]. The AIOS 5.777 ms two-node median starts after evidence is available. Comparing those values as a speedup would omit publication and waiting. Linux lockdep tracks kernel lock-class dependencies, which can expose a potential ordering error across separate executions [5]. AIOS answers whether a cooperating application currently reports a cycle. Retain the bounded detector and use lock ordering as the prevention strategy for code the team owns.

## 3. Resource management and recovery

| Study | Published endpoint | Equivalent AIOS evidence | Decision |
|---|---|---|---|
| Heracles, ISCA 2015 [6] | 90% average server utilization while meeting latency goals in its evaluated Google workloads | Sleeping test target. No request-latency or useful-throughput series | Measure application latency and completed work together. |
| Caladan, OSDI 2020 [7] | Under a memcached and garbage-collected workload shift, tail latency fell from 580 ms with Parties to 52 microseconds with Caladan | AIOS timed configuration restoration. A Python observer samples roughly once per second | Restrict the proposed controller to sustained pressure. Measure a request distribution before pursuing fast scheduling. |
| Linux cgroup v2 [8] | Relative CPU and device weights under contention. Memory high triggers reclaim and throttling | Every one of six VMware trials read back and restored its prior setting | A verified weight or threshold establishes configuration behavior. A busy sibling and application measurements are required to quantify service received. |

The [Ubuntu 26.10 measurements](../documentation/gp1-final/VM_RESULTS.json) recorded 2,010.6, 1,989.1 and 1,999.0 ms from applied readback to restoration with journal clearance for CPU, memory and I/O expiry. After audit corruption the same intervals were 307.4, 407.6 and 314.2 ms. Starting the clock at observed permit removal instead gives 0.2, 76.7 and 25.6 ms. Polling every roughly 25 ms can place two events in one poll. A control setting of 150 versus a sibling at 100 predicts a 60% share only for two eligible, continuously competing siblings under simple proportional scheduling. No share was measured in the sleeping-target fixture.

## 4. Observer cost

The [earlier observation](../documentation/gp1-final/MEASUREMENT.json) used 1.303% of one logical CPU. Five [fresh launches](observer.json) measured 1.428%, 1.138%, 1.114%, 1.094% and 1.045%. Each launch took ten samples. Peak RSS ranged from 27,860 to 28,148 KiB. The first run cost the most. Launch order, background activity and caching were uncontrolled. A speedup claim requires an interleaved comparison with the old build. This observer-only number excludes the lock publisher, dashboard browser and a foreground workload. Compare it with the [next experiment](PROTOCOL.md) before making any claim about whole-service overhead.

## Matched follow-up

In the [three-boot experiment](MATCHED_RESULTS.md), PSI alone at the old threshold would have triggered on 18 quiet CPU and I/O observation windows. Requiring active job misses eliminated those alerts. The separate reclaim experiment found three sustained slowdowns even with low PSI in two cases. The latency constraint in Heracles and the monitoring distinction in SRE chapter 6 motivate measuring both application progress and competing work. Our 75.07% minimum memory peer count failed the lab floor. Those studies supply design principles. Hardware, jobs and objectives differ, so their published effects cannot serve as paired baselines here. [Sources 1, 6, 8 and 11](SOURCES.md)

## Why measure the peer on every RAM comparison?

[The full-window test](RAM_WINDOW_RESULTS.md) reports 4,443 background copies in one D window against 6,804 under observation. The foreground latency result would have hidden that loss in competing work. Heracles places constraints on a latency-sensitive service while accounting for other useful work. Our fixture measures the latency tail and the count of completed jobs separately. The test uses one guest, one bounded foreground and one continuous job per arm. It has no common throughput unit with a production cluster. See [the literature register](SOURCES.md) and [the scheduling follow-up](RAM_PEER_RESULTS.md).
