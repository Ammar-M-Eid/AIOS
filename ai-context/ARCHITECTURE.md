# Architecture

The proposed flow separates collection, inference, decision/policy, guarded actuation, watchdog and read-only viewing. See [C4](../documentation/architecture/c4/README.md) and [behavior views](../documentation/architecture/uml-and-supporting-diagrams/README.md). Telemetry/decision and audit stores are separate [schemas](../documentation/data-model/README.md). Only the read-only demo is verified in this branch.
