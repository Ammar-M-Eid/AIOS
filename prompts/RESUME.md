# Resume AIOS engineering | 27 December 2026

## RAM deadlines | ubuntu-ram-deadlines from 48f6f2d

Freeze B/D/R and loaded F before scoring. See research/RAM_WINDOW_PLAN.md and tools/vmware/study.py. Three fresh isolated Ubuntu 26.10 launches are planned in order with identical reserved CPU placement. Keep every result. Check replay, recovery and the 80% floor before any claim. Models and slides remain deferred.

## RAM and report checkpoint | 27 December 2026

Checkout ubuntu-ram-window and fetch the [draft PR 10 against main](https://github.com/Ammar-M-Eid/AIOS/pull/10). Compare HEAD with the current remote and check GitHub Actions. Read [the final placement study](../research/RAM_RESERVED_RESULTS.md), [acceptance criteria](../research/RAM_WINDOW_PLAN.md), [evidence guide](../research/ram-window/README.md) and [review response](../documentation/gp1-final/REVIEW_RESPONSE.md). Run python tools/local_graph.py --check. Keep the generated index private.

Pilot 2961c95 failed a timer check. Default scheduler cca7cce and separate workers 181e2da both missed one background floor. The final reservation used 2a60976. With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed. All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. All nine scored VMs shut down cleanly. Each passed 31 Python and eight actor tests. The foreground still missed 235/810 deadlines under the final treatment. Counterfactual peer retention is a lab measure. Enrollment requires exact isolated and tick masks, two guest CPUs and owner-approved limits. Leave ordinary operation observation-only. Stop after the three predeclared series and retain every failure.

The independent GP1 review covered main at 30e2cdb. Runtime fixes at 1c83550 include rejection reasons and per-window audit evidence, collector state, heartbeat expiry, PSI preflight and HTML recovery. Check 31 Linux cases, 28 replay cases and five software regressions. Both live runs showed 16 frames, intact audit and no permit. Chrome reproduced disconnects and safe reconnection. Three Rust detector checks and nine current Rust actuator checks passed. The socket restart check was added after the guest bundle. Rehearse on the presentation device for owner approval. Leave university forms, individual credits, approvals and model artifacts private. Slides and model integration remain deferred.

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

Fetch Ammar-M-Eid/AIOS. Inspect git status -sb and git log -3. Check the gp1-defense-evidence pull request and its CI before resuming. Earlier [PR 3](https://github.com/Ammar-M-Eid/AIOS/pull/3) merged at 7852836. PR 5 merged the defense branch. Preserve other work. Read AGENTS.md, ai-context/STATUS.md, documentation/gp1-final/READINESS.md and the main prompt in this folder.

Ubuntu 26.10 is the selected target. Keep the day-to-day service read-only. No AI model work. Use tools/vmware only in a disposable guest. Check existing local media before downloads. Never publish raw logs, disks, private forms or telemetry.

VM runner 76036bb. The second boot passed six cgroup trials but two Python test modules could not import utilities. The corrected third boot passed all six controls, 24 Python tests and six Rust actuator tests. See documentation/gp1-final/VM_VALIDATION.md, VM_RESULTS.json and TEST_OUTPUT.txt for the successful run. No VM needs to be started for ordinary continuation. WSL compatibility checks passed under an unprivileged account. Do not run the service as root.

Review the semester package under documentation/gp1-final. The four private course sources were inspected. See [the submission checklist](../documentation/gp1-final/SUBMISSION.md). The 22-slide private deck and PDF are in Defense-Review beside the checkout on the authoring PC. Roster, roles, date, supervisor review and team rehearsal need confirmation. The unprivileged WSL run passed 26 Python tests and both scenarios. Three evidence tests passed separately. Six trial hashes matched, with 501 complete samples and 66 excluded. Use tools/validate_inventory.py --inspect only for trusted collector archives. Separate workload impact, crash and competing-writer tests from existing controller readback evidence. Obtain explicit authorization before any new live control session.

Refresh Graphify using ai-context/GRAPH.md and verify --check after edits. Update this prompt, the main prompt, STATUS and evidence before pushing. Check remote HEAD and CI. Do not merge without approval.
