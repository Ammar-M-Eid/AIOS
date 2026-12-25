# Resume AIOS engineering | 26 December 2026

Fetch Ammar-M-Eid/AIOS. Inspect git status -sb and git log -3. Check [PR 3](https://github.com/Ammar-M-Eid/AIOS/pull/3) and its latest checks. Use gp1-ubuntu2610-controls or its merged successor on gp1-final-readiness. Preserve other work. Read AGENTS.md, ai-context/STATUS.md, documentation/gp1-final/READINESS.md and the main prompt in this folder.

Ubuntu 26.10 is the selected target. Keep the day-to-day service read-only. No AI model work. Use tools/vmware only in a disposable guest. Check existing local media before downloads. Never publish raw logs, disks, private forms or telemetry.

VM runner 76036bb. The second boot passed six cgroup trials but two Python test modules could not import utilities. The corrected third boot passed all six controls, 24 Python tests and six Rust actuator tests. See documentation/gp1-final/VM_VALIDATION.md, VM_RESULTS.json and TEST_OUTPUT.txt for the successful run. No VM needs to be started for ordinary continuation. WSL compatibility checks passed under an unprivileged account. Do not run the service as root.

Review the semester package under documentation/gp1-final. The four private course sources were inspected. Outstanding items include confirmed date and roles, population of the private final template, review and rehearsal. Separate workload impact, crash and competing-writer tests from existing controller readback evidence. Obtain explicit authorization before any new live control session.

Refresh Graphify using ai-context/GRAPH.md and verify --check after edits. Update this prompt, the main prompt, STATUS and evidence before pushing. Check remote HEAD and CI. Do not merge without approval.
