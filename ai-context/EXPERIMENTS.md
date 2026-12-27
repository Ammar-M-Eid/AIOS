# Experiments

[Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

The [VMware test record](../documentation/gp1-final/VM_VALIDATION.md) covers normal lease expiry and watchdog revocation for CPU, RAM and device I/O. Repeat with [the isolated runner](../tools/vmware/README.md).

[Data evidence](../documentation/gp1-final/DATA_EVIDENCE.md) separates reported representation results from live WSL observations. Run the unit tests and demo described in [demo instructions](../gp1_demo/README.md). The detection scaffold requires independently labeled, run-grouped data and scikit-learn. No resource model has been evaluated on project data.
