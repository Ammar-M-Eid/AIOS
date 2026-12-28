# RAM startup on Ubuntu 26.10

T missed 26 of 270 early deadlines and 26 of 810 overall. The previous worker R missed 21 early and 81 overall on the same boots. T completed at least 80% of the background jobs in 9/9 pairs against observation and 9/9 against R. Minimum retention reached 122.69% and 88.46% respectively. The registered comparison failed.

[Two-page results](ram-window/RAM-startup.pdf) · [Frozen comparisons](RAM_WINDOW_PLAN.md) · [Earlier 25](RAM_TAIL.md) · [Guest build and replay](../tools/vmware/README.md)

## Why measure startup separately?

The prior [split series](ram-window/split/summary.json) missed 22 deadlines among the first 30 arrivals of nine bursts and three later. All nine first responses missed. The median first response was 43.639 ms. A first response that exceeds the next release can hold up subsequent jobs. Count that delay against each scheduled arrival. The old series cannot identify how much time the executor spent starting up. R adds that clock to the previous design.

We ran two fixed three-boot comparisons on one physical VMware host. Each boot used a new 512 MiB scratch disk, two vCPUs, 3072 MiB RAM and an offline Ubuntu 26.10 live guest. All three copies per series had the same launcher SHA-256. Source 6a2efc0 produced 511173284ef2d2eb1dd426acc969d7c85ac73b70676690abae7a4dc5269f5c5c. Source fbe39f5 produced 4c2156b5254c9d35b5e6057cab29ff2611d576493316747646c305584edbe358.

Each randomized block runs B (observe at 64 MiB), R (previous executor), and T (candidate). Both enrolled workers request the same temporary memory.high change from 64 to 160 MiB after the same eligibility checks. Only verified readback enables reuse. Each arm runs two histories of eight before the decision. We report decision time separately because the clock starts at scheduled release. No warmup jobs were added. The foreground receives 90 requests at 50 ms intervals. A response misses if it finishes more than 25 ms from release. The first 30 form the early window. A job counts for the peer after a full 4 MiB copy during 4.5 seconds. After timing the worker checks the 96 MiB destination. Ratios can exceed 100% when the candidate permits more copies. Each pair must satisfy 5T >= 4B and 5T >= 4R using unrounded counts.

## Confirmation on fresh guests

The enrolled foreground reader uses one helper to hash the middle slot of each request. Two reusable 512 KiB buffers replace two 4 MiB buffers. Each original slot feeds eight sequential reads into a single digest. Each block still verifies 270 ordered 4 MiB hashes. The first request pays for construction and first touch. The last pays for shutdown. The uncapped background loop shares guest CPU 1 with the helper.

The queue uses the native CPython FIFO and a single outstanding slot. This changes both import cost and the read size. The experiment measures the combined implementation. It cannot isolate either contribution. The [nonzero Linux fixture](../tools/vmware/test_startup.py) verifies slot order, tile positions and proof equality across all three modes. A guest scratch volume of zeros alone could hide repeated reads.

T met the first deadline in 7/9 blocks. Median first response was 15.401 ms versus 39.386 ms for R. Median initialization was 1.833 ms versus 19.169 ms. T missed 0 after the first 30. T received 9/9 leases. Median paired p95 change against B was -98.78% with boot medians of -98.78%, -99.13%, -98.58%. The median block p95 was 12.584 ms for T and 13.755 ms for R.

Decision, setup, first response and close are T milliseconds. Close is part of request 90. Setup is a component of first response. Each row covers one block. A row gives early misses followed by total misses. The loaded fault F has its own recovery measurement.

|Boot.block|Order|Decision|Setup|First|Close|R early/all|T early/all|B jobs|R jobs|T jobs|T/B %|T/R %|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1.1|BTR|202.30|1.591|15.401|0.858|1/1|5/5|6815|10593|10729|157.43|101.28|
|1.2|TBR|236.88|1.915|14.241|0.378|1/1|1/1|6728|10810|10833|161.01|100.21|
|1.3|BTR|288.76|1.910|16.172|1.277|8/68|0/0|7029|11196|11044|157.12|98.64|
|2.1|TRB|25.56|1.732|103.030|0.384|1/1|10/10|6040|9563|8744|144.77|91.44|
|2.2|TBR|202.90|1.755|13.718|0.353|2/2|0/0|5236|9002|9938|189.80|110.40|
|2.3|BTR|307.57|1.833|14.004|0.275|1/1|0/0|7021|11025|11183|159.28|101.43|
|3.1|TRB|25.52|1.981|103.286|0.618|2/2|10/10|6832|8914|8382|122.69|94.03|
|3.2|BRT|306.16|2.363|17.222|1.056|1/1|0/0|7028|11145|9859|140.28|88.46|
|3.3|BRT|294.33|1.771|14.898|1.481|4/4|0/0|5521|9514|11230|203.41|118.04|

[Boot 1](ram-window/tiles/boot-1.txt) | [Boot 2](ram-window/tiles/boot-2.txt) | [Boot 3](ram-window/tiles/boot-3.txt) | [Replay](ram-window/tiles/summary.json)

### Where the 26 losses occurred

Boot 1 missed requests 2 through 6 in block 1 and request 5 in block 2, using zero-based indexing. On both later boots T was the first arm. Each lost releases 0 through 9 in block 1 and met all remaining deadlines. No T block recorded a new high event or measurable memory PSI in the scored window. The 160 MiB setting was still present at completion. R received eight leases. Its single denial on boot 1 block 3 contributed 68 misses. T missed 26 against 13 for R in the eight jointly admitted blocks. These eight pairs are a diagnostic subset and cannot replace the nine registered pairs.

On boots 2 and 3 the first T issue occurred within 0.28 ms of release. Setup took 1.732 and 1.981 ms. First completion took 103.030 and 103.286 ms. The primary used 18.80 and 20.24 ms of thread CPU. The helper used 8.37 and 10.60 ms. These intervals overlap. Peak issue delay reached 151.928 and 151.837 ms. Even removing the measured initialization time would leave both first responses late. The two slow starts occur when T leads the guest. Launch order and contention are plausible contributors. Establishing a cause would require scheduler traces and a prospectively balanced first-arm comparison.

## Rejected general queue

T missed 49 of 270 early deadlines and 75 of 810 overall. The previous worker R missed 17 early and 19 overall on the same boots. T completed at least 80% of the background jobs in 9/9 pairs against observation and 9/9 against R. Minimum retention reached 135.69% and 80.75% respectively. The registered comparison failed.

T met the first deadline in 6/9 blocks. Median first response was 19.668 ms versus 43.314 ms for R. Median initialization was 2.471 ms versus 19.438 ms. T missed 26 after the first 30. T received 9/9 leases. Median paired p95 change against B was -98.25% with boot medians of -98.55%, -98.25%, -98.21%. The median block p95 was 13.168 ms for T and 14.988 ms for R.

T ran first on every boot in this series. All 49 early losses came from the first T block on each boot. The first T burst on boot 1 had 20 early misses and two later. Its first response took 78.932 ms although setup occupied 11.893 ms. Boot 3 recorded a peak release delay of 418.606 ms. Those bursts had no measured memory stalls or new high events in the scored interval. The samples leave scheduling and guest startup effects unresolved. Comparing orders on different boots introduces uncertainty. The three-boot stop rule retains both the adverse order and its full cost.

|Boot.block|Order|Decision|Setup|First|Close|R early/all|T early/all|B jobs|R jobs|T jobs|T/B %|T/R %|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1.1|TRB|381.77|11.893|78.932|0.992|5/5|20/22|6611|10496|9677|146.38|92.20|
|1.2|RBT|290.74|2.401|19.668|2.396|1/1|0/0|6082|10578|8759|144.02|82.80|
|1.3|RTB|286.05|2.601|20.216|1.050|1/3|0/0|5127|6603|9848|192.08|149.14|
|2.1|TRB|230.01|8.963|63.625|6.073|3/3|8/12|5264|9890|9286|176.41|93.89|
|2.2|RTB|202.41|2.191|19.047|1.892|2/2|0/0|6348|7868|9497|149.61|120.70|
|2.3|TRB|277.94|2.471|16.285|1.569|1/1|0/1|6118|10483|8465|138.36|80.75|
|3.1|TRB|408.42|4.112|86.400|0.803|1/1|21/40|6666|8678|9045|135.69|104.23|
|3.2|TBR|203.84|2.260|19.157|0.922|1/1|0/0|5257|9549|10786|205.17|112.95|
|3.3|RTB|284.93|2.169|18.239|0.689|2/2|0/0|6564|9877|10773|164.12|109.07|

[Boot 1](ram-window/startup/boot-1.txt) | [Boot 2](ram-window/startup/boot-2.txt) | [Boot 3](ram-window/startup/boot-3.txt) | [Replay](ram-window/startup/summary.json)

## Trace amendment

One diagnostic sample in tiled boot 1, block 2, T, zero-based request 12 exceeded the former CPU sanity limit. It used 13.961833 ms of thread CPU against 12.733468 ms of active wall time. The difference exceeded the 1 ms allowance by 0.228365 ms. The worker reads the thread clock after the response timestamp. The trace cannot identify the cause of the difference. After observing this exception we amended offline validation for this profile. We bound primary thread CPU by issue to next issue plus 1 ms where the successor exists. This weaker bound can include idle time. A second check caps total primary CPU at summed active wall time plus 1 ms per burst. The last job and all historical profiles retain the service bound. The original validator rejects that trace. All deadline counts still derive from finish minus scheduled release. The amendment affects a diagnostic check and retains all samples.

[Guest clocks](../tools/vmware/study.py) · [Replay checks](../tools/vmware/matched.py) · [Block calculations](../tools/vmware/tail.py)

## Recovery and limits

All six fresh Ubuntu 26.10 boots passed CPU, memory and I/O expiry and forced recovery checks, 36 controls in total. Each guest passed 31 Python and nine Rust actuator tests. The six additional loaded faults restored 64 MiB. The longest observed delay from loaded revocation to restoration was 77.57 ms.

**Tiled confirmation.** The three loaded fault leases lasted 898.960, 912.610, 895.860 ms. Restoration followed permit revocation by 25.450, 25.750, 0.260 ms respectively.

**General queue.** The three loaded fault leases lasted 992.010, 990.510, 920.180 ms. Restoration followed permit revocation by 76.130, 77.570, 26.050 ms respectively.

The watchdog ran in a separate process while F damaged the synthetic audit stream. Count F separately because the experiment deliberately invalidates its permit. Keep the two scored comparisons separate because they use different workers. Each arm includes time spent waiting for prior responses. Passing this study requires fewer early and total misses than both the archived split worker and same-boot R, both peer floors in all blocks, at least a 10% median paired p95 improvement against B and improvement within every boot. These are descriptive measures for the cooperating application on one host. They cannot establish a machine-independent deadline guarantee or the separate benefit of the threshold change. Ordinary use remains read-only.
