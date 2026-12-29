# AIOS project instructions

Read [status](ai-context/STATUS.md) and the [GP1 audit](documentation/gp1-final/READINESS.md) first. Use the linked source relevant to the task. The canonical design is under documentation/.

Use the [software engineering evidence](documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md) for current test counts, guest scope and requirement status. Keep the paced B/R/T study frozen. Historical smoke logs and the closeout image have different suite versions. A new guest test requires a corresponding explicit replay marker and coverage fixture.

## Scope and safety

AIOS is a Linux user-space optimizer for CPU, memory and I/O pressure. Start in OBSERVE_ONLY. Keep collection, inference, policy, actuation and watchdog separate. Resource-specific control requires independent owner approval, identity and freshness checks, bounded values, readback, audit and guarded recovery. The dashboard is read-only. Do not add arbitrary commands, process termination or memory.max writes.

Do not run stress workloads or host control without explicit authorization and an isolated test plan. Keep private telemetry, course forms, credentials, datasets and model weights out of the public repository. Preserve missing values and distinguish measured pressure from predictions and observed deadlocks.

## Verification and handoff

Build the Rust detector first using [the Linux runbook](gp1_demo/README.md). Run `python -B -m unittest discover -s tests -v`. On Linux run `python3 -B -m gp1_demo --samples 4 --interval 0.5`. Record environment, revision, commands and limits. Update STATUS.md and evidence links when results change. Do not claim target validation from WSL.

Inspect Git status and upstream before syncing. Preserve dirty work. Commit sanitized changes on a task branch; obtain authorization before publishing sensitive content or merging.

Before resuming, read [the restart prompt](prompts/RESUME.md) and run `python tools/local_graph.py --check`. At each meaningful checkpoint update the [main prompt](prompts/GP1_FINAL_CODEX_PROMPT.md), restart prompt and STATUS with the branch, verified evidence and remaining work. Stage new public files, run `python tools/local_graph.py --refresh` then `--check` per [Graphify instructions](ai-context/GRAPH.md). Keep the graph local. Record any failure explicitly.
