# Decisions

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [test conditions](../documentation/gp1-final/VM_VALIDATION.md).

The design defaults to OBSERVE_ONLY and separates CPU weight, memory high and I/O controls. See [resource scope](../documentation/requirements/AIOS_Resource_Control_Scope.md). The GP1 slice emits sanitized summaries without actuation. This is an implementation choice for safe demonstration; team approval for full scope remains open.
