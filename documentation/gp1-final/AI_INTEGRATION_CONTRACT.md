# Interface to the AI team

**GP1 delivers an observation-only Python adapter and deterministic fixtures.** The adapter accepts one approved local frame and one optional provider reply. It has no access to a permit, policy socket or resource controller. The normal observer exports frames only when requested and keeps the producer disconnected. A privileged action requires the independent, opt-in proposal and actuator path.

[Executable interface](../../gp1_demo/inference.py) | [Mock and contract checks](../../tests/test_inference.py) | [Editable interaction](../architecture/uml-and-supporting-diagrams/18a_forecast_boundary.mmd) | [Rendered diagram](../architecture/uml-and-supporting-diagrams/18a_forecast_boundary.svg)

## Versioned input

`runtime.features` projects a v1 sample into private, atomically replaced features.json when collect has --export. Preserve boot and run, monotonic ns and UTC, host, quality, processes and omitted count. A process key binds boot, PID and /proc/PID/stat field 22 in kernel clock ticks. A missing PID, changed ticks or boot, a duplicate row or unavailable required feature invalidates that example. Deltas use measured interval_ns between adjacent readings, up to five seconds. Counter reset, warmup, a backwards clock and schema changes break rates. Disappearing PIDs are omitted with a reason. A skipped PID due to the configured cap contributes to omitted.

| Source | Encoding and conversion |
|---|---|
| /proc/stat | Aggregate and keyed cores use the first eight counters. CPU busy excludes idle and iowait. Guest time is included once. A process can exceed 100% of one CPU. |
| /proc/meminfo, stat and vmstat | Convert KiB to bytes and RSS pages to bytes. Page counters and per-second deltas have separate fields. |
| /proc/diskstats and PID/io | Major:minor sectors to 512 bytes and storage bytes per process. Deltas use seconds. Parent and partition totals can overlap. |
| /proc/pressure | Percentages over 10/60/300 seconds and cumulative microseconds. CPU full at system scope is undefined. Preserve null, even on kernels printing zeros. |
| quality | Missing, unavailable or denied values are null or omitted with a source reason. Rejected measurements cannot become measured idle time. |

## Forecast v1

Call `inference.request` with the feature frame, cpu, memory or io resource, PID, start ticks, trusted boot and local monotonic time in ns. Keep the original request private to the caller. For tensor input use the following order explicitly. JSON object ordering carries no model semantics.

1. host_cpu_pct, process_cpu_pct, psi_some_avg10_pct, all percentages. Validate host and PSI in [0,100]. Process CPU can exceed one core.
2. Append total_bytes, available_bytes, rss_bytes for memory or read_bytes_s, write_bytes_s for I/O. CPU has no suffix. Required values must be present, finite, nonnegative and measurable. Booleans cannot substitute for counters. Preserve the quality dictionary of the source window alongside the correlation key.

The schema is `aios.forecast.v1`. The resource, boot, run, pid, start_ticks, feature_cutoff_ns, interval_ns and horizon_ns travel with the schema. Together they identify the request. Keep boot and run opaque. The cutoff is sample start on the local monotonic clock. The horizon is one second. The producer receives these fields and features. A reply echoes the context exactly and adds only prediction_ns, model_version, label and confidence. Validate against the pinned model token and original request, with cutoff <= prediction <= receipt < cutoff + horizon. Use one reply per request. Input and response must use the same local time domain.

Use pressure or clear with a numeric confidence in [0,1], or abstain with null confidence. The metric belongs to the provider. Its calibration requires separate evaluation. `observe` reads one private regular file of at most 4096 bytes. Missing producers, transport errors, timeouts, abstentions, identity changes, stale windows, nonfinite values, duplicate fields or schema mismatches leave the fallback disconnected from control. The adapter supplies no IPC supervisor or live model timeout guarantee. Local read delay is charged against freshness. Never point the proposal reader at a prediction file.

## Collector compatibility

Compared [system_collector.py at 173b944](https://github.com/Ammar-M-Eid/Data_Collection_AIOS/blob/173b944/system_collector.py) by source inspection. Its snapshot preserves raw pressure lines and optional per-PID stat, status, io and schedstat. Its summary emits machine features. Retain monotonic_timestamp_ns for ordering, use unix_timestamp_ns for UTC and bind a campaign identifier, boot ID and tick rate from separately reviewed provenance. Reject mixed boots and missing start ticks.

| Campaign | GP1 conversion |
|---|---|
| cpu_busy_pct | Derive over two valid eight-counter rows. Reject fabricated defaults when a stat line is missing. Per-core and process values require raw input. |
| resource_psi_some_avg10 | Parse numeric percent, leave blank unknown. Ignore host CPU full. |
| meminfo_MemTotal and meminfo_MemAvailable | Verify kB units on the source then scale by 1024. RSS requires a same-identity process row. |
| diskstats_json | Resolve major/minor and counter schema from raw records. Keep partitions distinct. Use process io deltas for the contract. |

Summary-only rows cannot supply trustworthy process windows. AI owners must confirm target semantics, feature approvals, schema evolution, model version, package and output calibration on consented inputs. Security owners must authorize the producer identity, file access, retention and any transport. GP1 includes no model measurements.

## Consumer checklist

Keep one trusted request object per resource and enrolled identity. An interval qualifies only after two valid snapshots. Discard unmatched outputs on restart, release or PID change. A sequence number can be derived from the feature cutoff within a run. Lock files and filesystem ownership belong to the application owner. Forecast replies and proposals require distinct paths, separate parsers and separately approved identities.

Synthetic verification uses `python3 -B -m unittest discover -s tests -p test_inference.py -v` and `tests/test_handoff.py`. The fixture provider responds deterministically at the cutoff. Changing the identity, age, reply schema, resources, horizon, model or confidence rejects the response. The tests ensure an otherwise valid forecast cannot be parsed as a privileged proposal.


### Fixture-only integration

Use this example after generating a local process frame with the exported v1 projection. Call the observer under the same boot and run as the collector. The feature file is private and may contain live measurements. A fixture must be separate from the operating state.

```python
from gp1_demo import inference

wanted = inference.request(frame, "cpu", pid, start_ticks, boot, now_ns)
fixture = {k: v for k, v in wanted.items() if k != "features"}
fixture.update(prediction_ns=now_ns, model_version="test-1", label="abstain", confidence=None)
assert inference.validate(fixture, wanted, now_ns, "test-1") is None
```

The signed-off provider schema, calibrated labels, data release, service UID and acceptance thresholds are team responsibilities. Only the mock provider was exercised. Split by run and host before window formation. A label must follow the feature cutoff, even when a late event arrives out of order. No raw telemetry, training run or model artifact accompanies this interface.


The exact four reply fields are prediction_ns, model_version, label, confidence. Every other key must match the caller-owned context. The finite feature map for each source appears in the adapter and test code.


### Consent boundary

Capture an explicit PID set whenever possible. Use private access and an approved retention period. Do not export command lines, paths, argument vectors, private serial text or unapproved dataset columns. The dashboard displays measurements, input validity and process decisions only. A model owner must specify score calibration and associated rejection thresholds before any predictive claim. A producer should use a new model version when features change. The exact tie-break if more than one resource is scored is to abstain from privileged action.
