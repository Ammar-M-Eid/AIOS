# Experiments

The fixed CPU weight reduced median paired p95 by 18.26% across three Ubuntu 26.10 boots. In a fourth boot the revised memory gate detected all three sustained slowdowns. Each lease raised full-window p95. Keep the service in observation mode. [Matched results](../research/MATCHED_RESULTS.md) and [reproducible evidence](../research/matched/README.md).

**Earlier pilot.** [Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

The [VMware test record](../documentation/gp1-final/VM_VALIDATION.md) covers normal lease expiry and watchdog revocation for CPU, RAM and device I/O. Repeat with [the isolated runner](../tools/vmware/README.md).

[Data evidence](../documentation/gp1-final/DATA_EVIDENCE.md) separates reported representation results from live WSL observations. Run the unit tests and demo described in [demo instructions](../gp1_demo/README.md). The detection scaffold requires independently labeled, run-grouped data and scikit-learn. No resource model has been evaluated on project data.

## Matched evidence boundary

Use [7f80c29 design](../research/MATCHED_PLAN.md) for 108 paired-arm observations and 27 diagnostics. The [f8e3b34 follow-up](../research/RECLAIM_CHECK.md) supplies 12 paired-arm observations and three diagnostics. Recompute the primary paired summary separately from the memory qualification. The boot is the independent guest restart and the randomized block is the comparison unit.
