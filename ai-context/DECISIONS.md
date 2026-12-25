# Decisions

The design defaults to OBSERVE_ONLY and separates CPU weight, memory high and I/O controls. See [resource scope](../documentation/requirements/AIOS_Resource_Control_Scope.md). The GP1 slice emits sanitized summaries without actuation. This is an implementation choice for safe demonstration; team approval for full scope remains open.
