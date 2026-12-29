# AIOS supporting software-engineering diagrams

## GP1 implementation boundary

The [forecast contract](../../gp1-final/AI_INTEGRATION_CONTRACT.md) binds one process-scoped reply to its local source window. The optional GP1 adapter runs separately from the proposal reader. The inference-to-policy connection in the design views needs GP2 approval. The monitoring service stores private SQLite samples and a separate audit chain. GP1 implements advisory mutex evidence, a read-only HTTP projection and a separate guest-only lease endpoint. See [the execution trace](../../gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md).

[Sequence 03a source](18a_forecast_boundary.mmd) · [SVG](18a_forecast_boundary.svg) · [PNG](18a_forecast_boundary.png)


This folder contains 24 numbered supporting views. C4 architecture is maintained separately in [`../c4/`](../c4/README.md) and is not recreated here.

## Start here

- [Diagram Guide (PDF)](AIOS_Diagram_Guide.pdf) and [editable DOCX](AIOS_Diagram_Guide.docx)
- [Notation and consistency audit](AIOS_Diagram_Notation_Audit.md)
- [Contact sheet](AIOS_Diagram_Contact_Sheet.jpg)
- [Object design, SOLID, and patterns](OOD_SOLID_and_Design_Patterns.md)
- [All diagram sources and renders](.)

Each numbered diagram has an editable PlantUML or Mermaid source and canonical SVG/PNG exports. The guide explains the notation and cross-view boundaries; the audit records the rationale and evidence limits. Use the exported image when placing a diagram in slides or reports, and keep its source and export together. In this repository the files are colocated in this folder; the authoritative working copies are under `01_Diagrams` in the A: project workspace.

The set covers operational context, software architecture, UML component/use-case/activity/class/deployment/state views, behavior sequences, a DFD-style trust-boundary view, resource/action flows, and the UC-14 read-only interaction detail. Diagrams document a proposed design and do not establish implementation or target-host validation.
