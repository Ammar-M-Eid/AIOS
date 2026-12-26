# Resume AIOS engineering | 26 December 2026

## Ubuntu 26.10 workload checkpoint

Use branch ubuntu-workload-study or its merged successor against gp1-final-readiness. It builds on research-evaluation PR 6. Verify Git state and [PR 7](https://github.com/Ammar-M-Eid/AIOS/pull/7) checks. Read [the primary report](../research/WORKLOAD_RESULTS.md), [data dictionary](../research/workload/README.md) and [lab runbook](../tools/vmware/README.md).

The final guest at 89f9289 completed 45 cases, 29 Python tests and seven Rust actuator cases. It verified six sleeping-target expiry and rollback cases plus three loaded journal recoveries after controlled audit corruption. Earlier attempts include a missing group prefix, a worker timeout, 44 of 45 rows and an image missing a Python dependency. Keep the earlier matrices separate. The stricter permit regression now passes inside the guest. The VM powered down.

The fixed CPU candidate reduced median block p95 12.96% against observation. The gated arm abstained in 9/9 comparisons. Its I/O variation cannot be credited to control. Memory and I/O need more independent evidence. Keep the daily service read-only. AI models stay deferred. Next run matched observer configurations with independent workload traces. The current evidence does not cover hard crashes, external writers or long-term deployment. Retain normal safety checks and Ubuntu 26.10 as the target. Refresh both prompts, STATUS and Graphify before publication.

## Previous research checkpoint

## Earlier defense checkpoint

Fetch Ammar-M-Eid/AIOS. Inspect git status -sb and git log -3. Check the gp1-defense-evidence pull request and its CI before resuming. Earlier [PR 3](https://github.com/Ammar-M-Eid/AIOS/pull/3) merged at 7852836. PR 5 merged the defense branch. Preserve other work. Read AGENTS.md, ai-context/STATUS.md, documentation/gp1-final/READINESS.md and the main prompt in this folder.

Ubuntu 26.10 is the selected target. Keep the day-to-day service read-only. No AI model work. Use tools/vmware only in a disposable guest. Check existing local media before downloads. Never publish raw logs, disks, private forms or telemetry.

VM runner 76036bb. The second boot passed six cgroup trials but two Python test modules could not import utilities. The corrected third boot passed all six controls, 24 Python tests and six Rust actuator tests. See documentation/gp1-final/VM_VALIDATION.md, VM_RESULTS.json and TEST_OUTPUT.txt for the successful run. No VM needs to be started for ordinary continuation. WSL compatibility checks passed under an unprivileged account. Do not run the service as root.

Review the semester package under documentation/gp1-final. The four private course sources were inspected. See [the submission checklist](../documentation/gp1-final/SUBMISSION.md). The 22-slide private deck and PDF are in Defense-Review beside the checkout on the authoring PC. Roster, roles, date, supervisor review and team rehearsal need confirmation. The unprivileged WSL run passed 26 Python tests and both scenarios. Three evidence tests passed separately. Six trial hashes matched, with 501 complete samples and 66 excluded. Use tools/validate_inventory.py --inspect only for trusted collector archives. Separate workload impact, crash and competing-writer tests from existing controller readback evidence. Obtain explicit authorization before any new live control session.

Refresh Graphify using ai-context/GRAPH.md and verify --check after edits. Update this prompt, the main prompt, STATUS and evidence before pushing. Check remote HEAD and CI. Do not merge without approval.
