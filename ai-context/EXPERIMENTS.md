# Experiments

**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

**Earlier matched comparison.** The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../research/MATCHED_RESULTS.md) and [reproducible evidence](../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

The [VMware test record](../documentation/gp1-final/VM_VALIDATION.md) covers normal lease expiry and watchdog revocation for CPU, RAM and device I/O. Repeat with [the isolated runner](../tools/vmware/README.md).

[Data evidence](../documentation/gp1-final/DATA_EVIDENCE.md) separates reported representation results from live WSL observations. Run the unit tests and demo described in [demo instructions](../gp1_demo/README.md). The detection scaffold requires independently labeled, run-grouped data and scikit-learn. No resource model has been evaluated on project data.

## Matched evidence boundary

Use [7f80c29 design](../research/MATCHED_PLAN.md) for 108 paired-arm observations and 27 diagnostics. The [f8e3b34 follow-up](../research/RECLAIM_CHECK.md) supplies 12 paired-arm observations and three diagnostics. Recompute the primary paired summary separately from the memory qualification. The boot is the independent guest restart and the randomized block is the comparison unit.

## RAM lease comparison

The [rules](../research/RAM_WINDOW_PLAN.md) cover three fresh guests with three B versus D pairs and a loaded F run each. Use the [replay tool](../tools/vmware/ram_window.py) and [field guide](../research/ram-window/README.md). Keep the timing pilot separate. Score all 90 responses including abstentions. Each competing worker has 4.5 seconds. One failure to retain 80% prevents admission.
