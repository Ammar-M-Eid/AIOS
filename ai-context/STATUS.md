# Status

Latest runtime review `bc5fd27` passed 11 Linux Python checks and 3 Rust checks. See [defense evidence](../documentation/gp1-final/SOFTWARE_DEFENSE.md).

The [observer runbook](../gp1_demo/README.md) includes the Rust build required for Linux tests. At runtime revision 7dfaee0 the integrated WSL suite passed 3 Rust and 10 Python tests. AI integration is deferred.

Baseline reviewed at `db1f886da04a5d4c9b763e31a5b8615e5461b3ac`. The GP1 branch adds a read-only demo, tests, evidence inventory, draft report and rehearsal guide. See [readiness](../documentation/gp1-final/READINESS.md) and [backlog](../documentation/gp1-final/GAP_BACKLOG.md).

Next obtain the final course forms/template, approved scope and date, resource-owner datasets, and authorized Ubuntu 24.04 access. Run `python -B -m unittest discover -s tests -v` and on Linux `python3 -B -m gp1_demo --samples 4 --interval 0.5`. Update the baseline revision when verifying a new commit.
