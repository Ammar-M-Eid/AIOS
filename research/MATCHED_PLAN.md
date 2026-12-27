# Matched pressure comparison on fresh Ubuntu 26.10 boots

Freeze this design before opening the new boot data. Use three sequential VMware live boots with distinct identities, new 512 MiB scratch disks and a common launcher. Each uses two virtual CPUs and 3072 MiB. Omit the network and shared folders. Record each public order seed and reject duplicate boot identifiers. Keep the hashed media and kernel consistent. The [pilot](WORKLOAD_RESULTS.md) is development evidence only.

## Decision at the foreground leaf

The previous rule demanded at least two missed 25 ms deadlines plus 1% matching pressure in each of two completed eight-request windows. That excluded the two positive memory reference cases. Now count service time inside the scheduled job after any deliberate sleep. Count deadlines separately from scheduled release. For memory require two active service misses in total across 16 requests, at least 0.1% memory PSI some in each window and a positive local memory.events high delta in each. Retain the two active misses and 1% matching pressure per window on CPU and I/O. Rejected or absent evidence never enables an action. The collector, peer credentials, PID start, control bounds, readback, permit and restore checks keep independent authority. The daily service remains read-only.

## Interleaved arms

All arms run the same collector every 400 ms, independent permit monitor, Rust socket listener, per-cgroup counters and foreground timer. A uses the old rule, B observes, C sets a fixed lab candidate and D uses the new rule. Measures start after the decision and readback. Each D or A intervention has a single two-second lease. C keeps the setting throughout evaluation. D includes the original value after lease expiry. Read back all final values and require the lease journal to clear. F forces one audit interruption per resource under load. Also run the six ordinary expiry and fault tests on every boot.

Shuffle resource and arm order using the reported boot seed. Three blocks per resource on each boot give nine matched blocks per resource. Keep the CPU hash, memory cache-read and direct I/O jobs, background jobs, initial settings and fixed values from [the earlier lab](WORKLOAD_PLAN.md). Use two prior windows of eight requests and then 90 scheduled requests spaced 50 ms apart. The evaluation is three times as long as the pilot. The first 30 responses form a secondary lease-window check. Keep one solo, one 35 ms delay and one forced audit case per resource outside the comparisons.

## Evaluation

Record both gates before intervening. Compare each decision with the next observation-only window B. Define a slowdown as at least 23 out of 90 responses over 25 ms. Report missed slowdowns and false positives separately. Also disclose eligibility on artificial delay and solo cases. The pilot did not capture the prior high deltas or active time. Use its data to explain the original failure, and reserve full gate evaluation for fresh windows.

For each resource pair C and D against B and compare D to C and A. Use nearest ranks and equal block weights. The pilot budget asks for at least 10% lower median paired p95 with at least 80% peer jobs in every pair. Report each boot separately, changes, misses, paired direction and recovery under contention. Retain every failure. Three boots on one physical machine support a feasibility decision. They cannot establish a production latency bound. Stop on a failed readback, failed restoration, journal conflict, OOM or instrument failure. Preserve the failure privately and investigate before another trial. Models stay deferred.

## How to interpret a quiet reference

For clarity, deadlines and stall time are distinct. A reference without sustained loss supplies a count for specificity and no positive denominator for recall. Compare both rules on each same B history before examining relative effects in A and D. The two memory failures in the short archived pilot have response misses, interval PSI and whole-case high counters. Their precise service-only counts and prior high deltas were unrecorded. Do not fill those fields retrospectively. [The separate reclaim check](RECLAIM_CHECK.md) increases the requested work with the frozen rule after a quiet first memory boot.
