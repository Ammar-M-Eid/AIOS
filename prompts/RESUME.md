# Resume AIOS engineering | 26 December 2026

Fetch Ammar-M-Eid/AIOS. Inspect git status -sb and git log -3. Use gp1-ubuntu2610-controls or its merged successor on gp1-final-readiness. Preserve other work. Read AGENTS.md, ai-context/STATUS.md, documentation/gp1-final/READINESS.md and the main prompt in this folder.

Ubuntu 26.10 is the selected target. Keep the day-to-day service read-only. No AI model work. Use tools/vmware only in a disposable guest. Check existing local media before downloads. Never publish raw logs, disks, private forms or telemetry.

First attempt exposed missing HOME and disabled IOCost. The rerun sets HOME per UID and enables IOCost only on the scratch device. Inspect the serial log for AIOS_LAB_PASS before claiming success.

Refresh Graphify using ai-context/GRAPH.md and verify --check after edits. Update this prompt, the main prompt, STATUS and evidence before pushing. Check remote HEAD and CI. Do not merge without approval.
