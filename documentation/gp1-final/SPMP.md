# AIOS Software Project Management Plan

27 December 2026 engineering checkpoint. The experiment owner preserved the failed pilot and completed two series of three new Ubuntu 26.10 guest boots. The test owner can reconstruct 18 paired comparisons, 36 independent controls and six loaded watchdog cases. The operations owner retains the read-only default. Both scheduler conditions missed the 80 percent minimum in one pair each. Close the background-work issue only after a complete independent replication clears every floor. Record every adverse case. See research/RAM_PEER_RESULTS.md and the test report.

26 December 2026. The two WSL scenarios passed. Use SUBMISSION.md for the private deck review, timing and approvals.

## 1. Product, users and release boundary
The immediate deliverable is an unprivileged Linux observation service for an operator who needs to distinguish resource stalls from a circular mutex wait. The operator can inspect CPU, memory, disk, process and pressure evidence, inspect collection quality, and verify the local audit chain. The application owner must opt into lock reporting. The service records no command lines or usernames.

The demonstration must run on live procfs, show ordinary locking and a deliberately induced cycle in separate sessions, and withdraw the verdict after publication stops. A static screenshot is the fallback if the machine fails. The lab controller is delivered separately for engineering review. Models, privileged deployment, broad lock coverage and claims of improved performance are outside GP1 acceptance.

## 2. Governance and staffing
The schedule in documentation/planning/GP1_GP2_Schedule.csv names software, security and resource-owner responsibilities. Confirm current assignments at the next planning review. The following responsibilities describe work, without certifying individual participation.

The software lead owns the runtime, interface freeze, tagged evidence and release checklist. The safety reviewer independently checks PID reuse, stale data, permission boundaries and recovery. The host owner supplies a private guest and authorizes any change to host controls. The resource owners check units, missingness and handoff compatibility. The report editor maintains the evidence matrix and submission copy. The supervisor confirms scope, timing and assessment rules.

Collect availability and dated issue or PR links from each member. Record the author, reviewer, decision, alternatives, impact and follow-up for every accepted change. Do not count overlapping reviews as separate implementation work. Any disputed safety decision keeps the affected adapter disconnected.

## 3. Work breakdown and dependencies
WP1. Baseline and requirements. The 52 catalog rows and one proposed deadlock extension are mapped in ENGINEERING.csv. Exit requires a reviewer to confirm scope and identify exclusions. The course denominator remains open.

WP2. Collection and persistence. Runtime 23b6a4f collects host and opt-in process observations, persists bounded samples and maintains an audit store. Exit evidence includes the live Linux run, counter regression checks and rolling retention test. Target guest verification remains open.

WP3. Diagnostics and presentation. The Rust checker consumes validated wait edges. The application publishes cooperating mutex state and the browser reads a loopback API. The two recorded sessions demonstrate a positive and a negative scenario. Rehearse on the presentation device and check the expiry transition.

WP4. Safety and operations. A separate watchdog checks sample age and audit health. The isolated Ubuntu 26.10 lab passed six control trials. The operator captured prior, applied and restored values in VM_RESULTS.json. The safety reviewer should check VM_VALIDATION.pdf against the trial code before sign-off. Supervisor and host-owner authorization, delegated targets, fixed bounds and recovery review precede wider deployment. A failed gate removes that experiment from the release.

WP5. Reporting and handoff. Freeze the tested code, attach logs and screenshots, check each claim against evidence, render the five-section report and obtain team approval. Retain a local presentation copy and a Git revision accessible from a second machine.

## 4. Schedule and capacity
D is the confirmed defense date, currently unknown. These relative dates are proposed internal checkpoints. D minus five days is the report deadline in the supplied brief. If any checkpoint has passed, escalate immediately and reduce optional scope.

D minus 14 days. Recheck the four reviewed private course sources, scope, owner availability and guest access. Reserve an isolated presentation device. D minus 10. Freeze interfaces and complete the clean-build rehearsal. D minus 8. Close critical defects and rerun the two demonstrations. D minus 6. Review the PDF, references, contribution record and submission permissions. D minus 5. Submit and retain receipt. D minus 2. Rehearse the timed discussion and restore the known working build. D. Present the approved scope and archive actual feedback.

The November planning file estimated 133–195 person-days for the whole project and 95–160 remaining at that time. Neither range is current earned effort. The following new estimate covers only release preparation. It excludes model work, live controller qualification and waiting for approvals.

Proposed effort in person-days. Scope and role verification 0.5–1. Clean build and guest qualification 1–2. Regression and evidence review 1–2. Report and template reconciliation 1–2. Rehearsal and device fallback 0.5–1. Total 4–8. These are planning ranges, not timesheets. Count available focused days per assigned person before D minus 6. Compare each gated task with its owner’s availability and compare the total with eight days. If capacity falls short, defer optional experiments and request a revised review window.

## 5. Resources, cost and measurement
Use the existing repository, a Linux guest with Python 3.10 or later, current stable Rust and Cargo, browser, Git and the locked libc dependency. Prepare dependency caches before going offline. Use one private working directory per session. The service defaults to 600 retained frames and a 128 MiB sample database page limit. The audit store needs separate free-space monitoring and retention approval.

No purchase, cloud allocation or monetary budget is approved in the evidence. Record actual equipment availability and any extra cost before commitment. The earlier ten-sample observation recorded 1.303 percent of one core and 27,896 KiB peak RSS. It excluded the dashboard client and lock detector. Use matched trials on the intended host before accepting a resource budget.

## 6. Monitoring, quality and change control
At each team review compare planned and completed work packages, unresolved defects by severity, test failures, reviewer availability and the next dependency. Maintain issue links and an accountable role. Evidence must name a revision, host, command and result. A failed test remains visible until a rerun on the corrected revision closes it.

Block release on an unauthorized write, incorrect cycle assertion, exposed sensitive data, broken audit check, failed build or irreproducible primary demo. For each blocker record reproduction, severity, responsible reviewer and corrected revision. A second reviewer checks safety changes. A green build alone cannot approve live control.

Use small task branches and reviewed PRs. Rebuild both Rust binaries from locked sources, rerun Linux tests and compare design and status documents. Include a migration decision before any persistent schema change. For rollback, stop the demonstration, preserve authorized diagnostics and restart the last verified revision with a fresh directory. An unresolved actuator journal requires manual host-owner review.

## 7. Risk register and responses
R1. Unconfirmed date or revised forms. High schedule impact. The team lead escalates when the freeze date is uncertain. Retain a marked working copy and avoid claiming template compliance.
R2. Hardware or guest mismatch. High demonstration impact. The host owner checks capabilities before rehearsal and keeps offline evidence available. Label any fallback with its original environment.
R3. Stale or conflicting ownership. High correctness impact. The diagnostics owner tests invalid evidence and expiry. Report unknown and require a fresh complete publication.
R4. Sensitive telemetry. High privacy impact. The operator uses a private single-user guest, restricts files and reviews every export. Remove unauthorized material from the release immediately.
R5. Interrupted resource lease. Critical safety impact. The security reviewer disables further trials after identity drift, lost health or unresolved recovery. Require a disposable guest and manual restoration review.
R6. Overstated results. High academic impact. The editor separates live observation, injected faults, file-backed tests, guest readback and future features in every exhibit.

## 8. Release and acceptance
The release record comprises the source commit, build lockfiles, test report, requirement matrix, live screenshot, operating guide, report and this plan. Keep raw process traces and university originals private. Acceptance requires the software reviewer, safety reviewer and team lead to record their decisions. The final course submission and supervisor acceptance are unconfirmed.

## 9. Planned and delivered software

The November GP1-01 and GP1-02 entries describe traceability and shared system design. The dated catalog and service work show design and implementation milestones. The 27 December RAM controls moved part of the later lab work into a bounded feasibility test. GP2 integration, team-approved actuals and time charged still need team evidence. The traceable engineering owner records the code and the reviewer signs acceptance. Neither a commit count nor an automated check can establish each member's contribution.

Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen.

The lab owner must review failed peer cases before any rollout. The release owner must record the candidate SHA, hosted verification and actual demonstration-machine evidence. The review response in REVIEW_RESPONSE.md lists the private evidence still needed.

## 10. Qualification decision

Actor and launch revision 2a60976 added a Linux CPU reservation to three individual guest starts. The work kept three observation-policy comparisons per guest with randomized order and no capped worker. The kernel reported that CPU 1 was excluded from load balancing and enrolled for full idle tick suppression on each boot. The workload checked each worker before and after every scored burst.

With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. The reserved guest profile cleared the fixed criteria on this host. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed.

All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. The six-second RAM profile covered the complete request train for all admitted cases. Watchdog readback was verified independently of the response clock. This environment covers three guest restarts per profile on one physical host. The default system remains in read-only mode. Use research/RAM_RESERVED_RESULTS.md for the latest pair counts, journals and peer budget.

The Rust socket restart test was added after the scored launchers were built. It passed under WSL in a nine-case actor test. Repeat that start path on the presentation appliance before issuing a new lab enrollment.

## 11. Deadline change review

The lab owner ran three fresh launches for a0541d4. The verification owner checks the unrounded copy counts in every block and retains adverse bursts. The release owner keeps ordinary service read-only.

The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed.

Boot 2 block 3 accounted for 61 misses after the pressure gate declined R. In block 1 of that guest, R received a lease and still missed 47. The 25 ms target starts at each scheduled arrival. Admission time precedes the burst. Replication on a second host and nonzero content remains open. Use research/RAM_DEADLINES.md for the concurrent comparison.

## 12. Deadline and background release check

The lab owner retained both failed configurations and ran split checks on three additional guests. The test owner checks each floor independently using integer counts before rounding. The release owner retains observation defaults.

The first candidate missed 87/810. Its weakest pair completed 3,879 jobs against 7,886 in observation and 8,361 with the previous controller. It failed the 80% test. The next candidate missed 174/810 with all peer floors intact. The two failed series have separate scores.

The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. Across nine fresh Ubuntu 26.10 launches, all 54 CPU, RAM and disk checks and nine loaded RAM faults restored their controls. The longest loaded rollback was 1023.21 ms from application. Each guest passed 31 Python and nine Rust actuator tests.

One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only. Review record research/RAM_TAIL.md. Independent replication and application integration remain open.

## 13. Startup qualification on 28 December 2026

The workload owner froze issue times, 25 ms deadlines, SHA order and both copy floors. The lab operator ran two ordered series of three fresh guests. The reviewer can reconstruct each result with tools.vmware.tail and inspect each guest in research/ram-window. The first queue failed with 75 misses. Keep that record for regression review. T missed 26 of 270 early deadlines and 26 of 810 overall. The previous worker R missed 21 early and 81 overall on the same boots. T completed at least 80% of the background jobs in 9/9 pairs against observation and 9/9 against R. Minimum retention reached 122.69% and 88.46% respectively. The registered comparison failed.

The diagnostic CPU check changed after one trace failed the previous bound. Track the index and original limit in research/RAM_STARTUP.md. Keep release-relative timing authoritative. Treat residual startup jitter and any background loss as release risks. Restrict the workload to opt-in study mode pending independent replication. This decision covers the semester demonstration on one host.
