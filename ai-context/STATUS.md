# Status

## Software review handoff | 27 December 2026

Use branch ubuntu-ram-window, stacked on ubuntu-matched-pressure PR 8. Fetch first and confirm HEAD and upstream. The branch includes default collector cca7cce, CPU enrollment 181e2da, complete evidence and observer fixes 1c83550. Review [the GP1 report response](../documentation/gp1-final/REVIEW_RESPONSE.md), [fresh VM results](../research/RAM_PEER_RESULTS.md), [qualification protocol](../research/RAM_WINDOW_PLAN.md) and [replay](../research/ram-window/README.md).

Frozen user criterion remains 80 percent in EVERY pair. The normal and split CPU placement both retained 80 percent in 8/9 pairs. Median paired p95 reductions were 94.04% and 95.56%. The lowest ratios were 65.30% and 77.97%. All 36 ordinary checks and six loaded watchdog trials restored. Preserve the incomplete engineering attempt. Keep OBSERVE_ONLY. Future work must record every background outcome and prevent competing-work loss. Preserve the 90 arrivals, permit, identity checks and independent rollback controls.

The private GP1 review covered main at 30e2cdb. Read the public disposition for SE-01 through SE-03. Rehearsal passed 31 Linux checks, 26 transcript checks, five software regressions, three Rust mutex and eight actuator tests. Live cycle and healthy scenarios each verified 16 frames. Chrome passed HTTP 503, tab switch and reconnect checks. Use the current revision for a separate presentation-device rehearsal. Keep team attribution, dates, signatures, course forms and model samples with their owners. Defer the deck and models. Graphify belongs locally.
Reproduce in a clean checkout with the latest test report and record the score before any change.

## Ubuntu 26.10 matched pressure checkpoint | 27 December 2026

Start from branch ubuntu-matched-pressure based on ubuntu-workload-study ([PR 7](https://github.com/Ammar-M-Eid/AIOS/pull/7)). Fetch first, inspect git status -sb, git log -3, current PR and both CI runs. Read AGENTS.md, [decision](../research/MATCHED_RESULTS.md), [offline replay](../research/matched/README.md) and [guest procedure](../tools/vmware/README.md). Refresh local Graphify on a clean clone. Treat older checkpoints below as history.

Revision 7f80c29 supplied three clean consecutive Ubuntu 26.10 guest boots with matched monitoring and 135 cases. The fixed CPU setting reduced paired p95 by 18.26% with minimum peer work 87.57%. RAM and device weight failed the screen. No sustained reference slowdown appeared. Revision f8e3b34 supplied a separate 15-case boot at 12 MiB per memory request. Revised detection caught 3/3 positive references and legacy caught 1/3. Three guest leases restored successfully. Full p95 rose in all three and the worst peer retained 75.07%. Keep this check separate. Across four boots all 24 expiry and watchdog trials and ten loaded audit faults recovered. Each guest passed 31 Python and seven actuator tests. All powered off.

Run the 20 offline evidence tests before further changes. Leave ordinary service in observation mode, models deferred and presentation work paused. Keep raw logs private. Future engineering needs independent traces, lease timing against responses, competing writers and crash recovery before any wider rollout. Keep experiments on disposable guests with approval. Update STATUS, both prompts, evidence hashes and local Graphify before each handoff.

## Historical workload checkpoint

Use branch ubuntu-workload-study or its merged successor against gp1-final-readiness. It builds on research-evaluation PR 6. Verify Git state and [PR 7](https://github.com/Ammar-M-Eid/AIOS/pull/7) checks. Read [the primary report](../research/WORKLOAD_RESULTS.md), [data dictionary](../research/workload/README.md) and [lab runbook](../tools/vmware/README.md).

The final guest at 89f9289 completed 45 cases, 29 Python tests and seven Rust actuator cases. It verified six sleeping-target expiry and rollback cases plus three loaded journal recoveries after controlled audit corruption. Earlier attempts include a missing group prefix, a worker timeout, 44 of 45 rows and an image missing a Python dependency. Keep the earlier matrices separate. The stricter permit regression now passes inside the guest. The VM powered down.

The fixed CPU candidate reduced median block p95 12.96% against observation. The gated arm abstained in 9/9 comparisons. Its I/O variation cannot be credited to control. Memory and I/O need more independent evidence. Keep the daily service read-only. AI models stay deferred. Next run matched observer configurations with independent workload traces. The current evidence does not cover hard crashes, external writers or long-term deployment. Retain normal safety checks and Ubuntu 26.10 as the target. Refresh both prompts, STATUS and Graphify before publication.

## Previous research checkpoint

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
