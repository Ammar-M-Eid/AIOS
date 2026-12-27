# Resume AIOS engineering | 26 December 2026

## Research checkpoint

PR 5 merged at 851f71a. Start from research-evaluation or its merged successor on gp1-final-readiness. Check the branch PR and CI. Read [the research index](../research/README.md), [software review](../research/SOFTWARE_REVIEW.md) and [next experiment](../research/PROTOCOL.md). The detector matched 775 synthetic graphs. One pair per resource limits the CPU and I/O pilot. Keep the two incomplete memory recordings excluded. Recheck the stricter watchdog permit parser in a future approved Ubuntu 26.10 guest. Local checks passed 29 Python discovery tests, three evidence tests and seven Rust actuator cases. Keep the next handoff current in both prompts, STATUS and Graphify.

## Earlier defense checkpoint

Fetch Ammar-M-Eid/AIOS. Inspect git status -sb and git log -3. Check the gp1-defense-evidence pull request and its CI before resuming. Earlier [PR 3](https://github.com/Ammar-M-Eid/AIOS/pull/3) merged at 7852836. PR 5 merged the defense branch. Preserve other work. Read AGENTS.md, ai-context/STATUS.md, documentation/gp1-final/READINESS.md and the main prompt in this folder.

Ubuntu 26.10 is the selected target. Keep the day-to-day service read-only. No AI model work. Use tools/vmware only in a disposable guest. Check existing local media before downloads. Never publish raw logs, disks, private forms or telemetry.

VM runner 76036bb. The second boot passed six cgroup trials but two Python test modules could not import utilities. The corrected third boot passed all six controls, 24 Python tests and six Rust actuator tests. See documentation/gp1-final/VM_VALIDATION.md, VM_RESULTS.json and TEST_OUTPUT.txt for the successful run. No VM needs to be started for ordinary continuation. WSL compatibility checks passed under an unprivileged account. Do not run the service as root.

Review the semester package under documentation/gp1-final. The four private course sources were inspected. See [the submission checklist](../documentation/gp1-final/SUBMISSION.md). The 22-slide private deck and PDF are in Defense-Review beside the checkout on the authoring PC. Roster, roles, date, supervisor review and team rehearsal need confirmation. The unprivileged WSL run passed 26 Python tests and both scenarios. Three evidence tests passed separately. Six trial hashes matched, with 501 complete samples and 66 excluded. Use tools/validate_inventory.py --inspect only for trusted collector archives. Separate workload impact, crash and competing-writer tests from existing controller readback evidence. Obtain explicit authorization before any new live control session.

Refresh Graphify using ai-context/GRAPH.md and verify --check after edits. Update this prompt, the main prompt, STATUS and evidence before pushing. Check remote HEAD and CI. Do not merge without approval.
