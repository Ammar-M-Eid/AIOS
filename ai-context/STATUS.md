# Status

## Research checkpoint

PR 5 merged at 851f71a. Start from research-evaluation or its merged successor on gp1-final-readiness. Check the branch PR and CI. Read [the research index](../research/README.md), [software review](../research/SOFTWARE_REVIEW.md) and [next experiment](../research/PROTOCOL.md). The detector matched 775 synthetic graphs. One pair per resource limits the CPU and I/O pilot. Keep the two incomplete memory recordings excluded. Recheck the stricter watchdog permit parser in a future approved Ubuntu 26.10 guest. Local checks passed 29 Python discovery tests, three evidence tests and seven Rust actuator cases. Keep the next handoff current in both prompts, STATUS and Graphify.

## Earlier defense checkpoint

PR 3 merged at 7852836. The defense branch merged through PR 5. Read [the defense checklist](../documentation/gp1-final/SUBMISSION.md) and [experiment record](../documentation/gp1-final/DATA_EVIDENCE.md). The private Defense-Review folder beside the checkout holds the editable final-template deck, notes and PDF. The deck passed a 22-page render review. The unprivileged WSL rehearsal passed 26 Python checks and both live cases. Three guest evidence checks passed separately. Six private archive hashes matched. Four complete trials yielded 501 samples and two incomplete memory runs remain excluded.

Next confirm names, contributions, presentation date, Q&A time and approved scope with the team. Rehearse together on the presentation machine. The private template and archives stay off GitHub. Keep the normal service in observation mode. Defer AI models.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [guest evidence](../documentation/gp1-final/VM_VALIDATION.md).

The [control branch review](https://github.com/Ammar-M-Eid/AIOS/pull/3) targets gp1-final-readiness. Use the [restart prompt](../prompts/RESUME.md) and [Graphify procedure](GRAPH.md) after cloning. Runner 76036bb includes the two missing guest test imports. The full guest run passed six control trials, 24 Python tests and six Rust actuator tests. WSL checks passed 24 Python, three detector and six actuator tests. The Python service refused root and passed as an unprivileged account.

## Service release 23b6a4f

The live defense launcher runs separate collector, watchdog and HTTP processes. Nine Rust and 24 Python tests passed locally. Two finite Linux runs demonstrated a real blocking cycle and ordinary locking. At that earlier milestone the actuator used files and sockets. Inference remains disconnected. See the operating guide, test report and SPMP in documentation/gp1-final. Use the service launcher for the defense. Earlier observer counts describe previous builds.


Latest runtime review `bc5fd27` passed 11 Linux Python checks and 3 Rust checks. See [defense evidence](../documentation/gp1-final/SOFTWARE_DEFENSE.md).

The [observer runbook](../gp1_demo/README.md) includes the Rust build required for Linux tests. At runtime revision 7dfaee0 the integrated WSL suite passed 3 Rust and 10 Python tests. AI integration is deferred.

Baseline reviewed at `db1f886da04a5d4c9b763e31a5b8615e5461b3ac`. The GP1 branch adds a read-only demo, tests, evidence inventory, draft report and rehearsal guide. See [readiness](../documentation/gp1-final/READINESS.md) and [backlog](../documentation/gp1-final/GAP_BACKLOG.md).

The four private course files were reviewed. Confirm scope, date, resource-owner datasets and the presentation machine. Run `python -B -m unittest discover -s tests -v` and on Linux `python3 -B -m gp1_demo --samples 4 --interval 0.5`. Update the baseline revision when verifying a new commit.
