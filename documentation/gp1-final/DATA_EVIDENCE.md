# Dataset and experiment evidence

The [Ubuntu 26.10 VM trials](VM_VALIDATION.md) measure control behavior. They supply no model labels or additional training, validation or test rows.

## Inventory

| Source | Evidence available | Gaps |
|---|---|---|
| CPU | No independently verified CPU dataset in this clone | Owner, files, labels, host/run split and version verification pending |
| RAM | No independently verified resource dataset in this clone | Owner, source, units, labels and split needed |
| I/O | No independently verified resource dataset in this clone | Owner, source, device scope, labels and split needed |
| Process-level | Historical passive Ubuntu 26.04 VMware capture reports 61 host and 19,276 process records | Raw capture absent here; identity and access restrictions apply |
| WSL demo | Four live read-only samples on Ubuntu 26.04.1 WSL2 | No labels, training or target-host evidence |

The prompt reports six ZIP hashes matched in a previous local review, four complete CPU/I/O control or stall trials and two incomplete memory trials. The original manifest and archives are unavailable in this clone. Completion of a trial does not establish a deadlock. Keep incomplete trials separate. A deadlock label needs independent lock and progress evidence.

## Reported representation experiment

The prior conversation identifies dataset version 20261224_042946_006052, 73,790 training rows, 12,600 validation rows and 105 features; resource scope is unverified. It reports verified fingerprints, 12 of 12 successful train/validation conversions, and no test dataset loaded. These numbers were not independently rerun.

| Strategy | Training memory reduction | Maximum relative error |
|---|---:|---:|
| DT01 original | 0% | 0 |
| DT02 float64 | 0% | 0 |
| DT03 float32 | 50% | 5.96e-8 |
| DT04 lossless mixed | 25.48% | 0 |
| DT05 float32 mixed | 53.57% | 5.96e-8 |
| DT06 selective float16 | 63.81% | 4.88e-4 |

DT04 preserves numerical values in the reported check. DT05 and DT06 need model-quality validation. Integer policy was revised after validation exceeded the training range for procs_running. Fit conversion rules on training only and handle out-of-range values explicitly; do not infer safe deployment from these two splits.

## Storage investigation

The prior discussion proposed CSV, gzip CSV, Parquet with several codecs, Feather and NPZ. No completed storage benchmark result or files were supplied in the visible context. Run python tools/benchmark_storage.py INPUT.parquet --repeats 3 on an authorized numeric frame, or use Feather input. Repeat for each representation and split. The script reports size, median write/read time and value/dtype preservation, and removes temporary files. Requires pandas, NumPy and PyArrow. CSV may change dtypes. A synthetic three-row smoke check passed all 11 formats; its timings do not characterize the project dataset. Avoid publishing raw telemetry.

## Validation protocol

Use a private manifest with entries containing id, relative file, sha256, state and label_evidence. Run `python tools/validate_inventory.py PATH_TO_MANIFEST` to verify local file hashes. A hash establishes integrity against the supplied manifest only. Check schema, timestamps, units, missingness, run/host groups and labels separately.

For a validated binary current-state dataset, `python tools/benchmark_detection.py DATA.csv` compares a train-fitted PSI threshold and logistic regression on grouped validation. Requires scikit-learn. See the script for columns. This is a starting baseline, not a completed resource experiment. A run cannot cross splits. Host generalization requires a separate host-held-out design. The script does not score test rows. Use independent labels, not labels derived from the same PSI threshold. For forecasting, define future event windows and causal features separately. Report false alerts per hour with an explicit alert policy and measure CPU/RAM overhead independently.
