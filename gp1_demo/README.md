# Read-only GP1 demo

The demo reuses the local procfs collector module and summarizes host PSI and the current process. It uses no cgroup writes, stress workloads or inference. Run in an authorized Linux environment with Python 3.10 or later.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m gp1_demo --samples 4 --interval 0.5
```

Expect OBSERVE_ONLY, environment capabilities and four summaries. CPU utilization begins with null during counter warmup. Missing PSI is null with a quality flag. The output includes no process IDs or boot identifiers. This demo is a telemetry-to-summary slice, with no model, policy, action or measured benefit.

The [recorded run](../documentation/gp1-final/WSL_DEMO_RESULT.json) used Ubuntu 26.04.1 WSL2. Repeat on an approved Ubuntu 24.04 host before claiming target compatibility. Use the recorded JSON as an offline fallback and label it as a prior run.
