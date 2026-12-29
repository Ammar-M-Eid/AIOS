# Defense storyboard and rehearsal

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../../research/RAM_TAIL.md) · [Three-page comparison](../../research/ram-window/RAM-tail.pdf) · [Timing summary](../../research/ram-window/split/summary.json) · [Rejected trial](../../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../../research/RAM_DEADLINES.md) · [One-page results](../../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../../research/ram-window/deadline/summary.json)


With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. [Reserved-CPU measurement](../../research/RAM_RESERVED_RESULTS.md) and [qualification rules](../../research/RAM_WINDOW_PLAN.md).

**How can the memory fix work while the workload slows down?** The rule uses completed jobs and high events to flag an impending slowdown. In the fourth guest the new gate flagged three positive histories, including two that escaped the old rule. A short increase of memory.high lowered early p95, then the 90-response p95 rose each time. In one block the competing worker completed only 75.07% of its reference jobs. Use [the block table](../../research/MATCHED_RESULTS.md) to explain the release decision.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [guest evidence](VM_VALIDATION.md).

## Service release 23b6a4f

The live defense launcher runs separate collector, watchdog and HTTP processes. Nine Rust and 24 Python tests passed locally. Two finite Linux runs demonstrated a real blocking cycle and ordinary locking. At that earlier milestone the actuator used files and sockets. Inference remains disconnected. See the operating guide, test report and SPMP in documentation/gp1-final. Use the service launcher for the defense. Earlier observer counts describe previous builds.


Use the [six-minute engineering demonstration](SOFTWARE_DEFENSE.md) across the design and demo segments below.

Working storyboard for the final template. The private 22-slide university template was reviewed. Use the populated [slide sequence and timings](SUBMISSION.md) for the rehearsal. The earlier storyboard below provides additional talking points. Presenter assignments below are roles only, pending team agreement.

## Proposed 30-minute run

Assume 24 minutes of talk and 6 minutes of questions until the committee confirms the allocation. Use a timer and record actual durations. If questions are outside the 30 minutes, revise the schedule.

| Time | Presenter role | Content |
|---|---|---|
| 0–3 min | Opening | Cover, confirmed roles, motivation and problem |
| 3–7 min | Research | Background, literature search, alternatives and local evidence gaps |
| 7–11 min | Requirements | Users, market hypothesis, prioritized requirements and scope |
| 11–16 min | Design | Collection method, context, C4, ERD, DFD, sequence and use cases |
| 16–21 min | Demo | Dataset alternatives, chosen-data status, implementation and read-only demo |
| 21–24 min | Evaluation | Reported conversion results, evaluation plan, conclusions and GP2 |
| 24–30 min | Team | Questions and references as needed |

## Slide content

| Slide topic | Visual or source | Speaking cue |
|---|---|---|
| Cover and roles | University cover from final template | Introduce verified team roles |
| Motivation | Pressure and response diagram | Explain why pressure can affect workloads |
| Background | PSI and systemd comparison | Distinguish measurement from response |
| Problem | Evidence register | State local evidence gap |
| Literature | Search log and comparison table | Explain inclusion and method rationale |
| Market need | Candidate-context table | State that demand is unvalidated |
| Business model | Proposed stakeholder and value map | Present as a hypothesis |
| Alternatives | Market alternatives matrix | Explain limits of each comparison |
| Proposed solution | C4 context | Identify system boundary |
| User analysis | Use-case catalog | Identify intended users and permissions |
| Requirements | Priority matrix | Show safety and observability priorities |
| Method | Collection pipeline | Explain timestamps and missing data |
| Architecture | C4 container view | Separate inference and action |
| Data model | Telemetry and audit EERDs | Explain independent stores |
| Behavior | DFD, sequence and use-case views | Trace a sample through quality checks |
| Dataset alternatives | Candidate-source table | Compare target capture, public and synthetic data |
| Dataset status | Inventory and provenance | State what is verified and missing |
| Implementation | Demo flow | Explain the read-only implementation |
| Demo | Terminal and saved WSL result | Show a bounded run or saved fallback |
| Evaluation | Baseline and candidate plan | Explain grouped splits and held-out test |
| Results | Reported conversion table | Separate reported memory figures from accuracy |
| Planning and ethics | Backlog and safety decisions | Explain consent, minimization and alternatives |
| Conclusions | GP2 gate sequence | Identify open work and approvals |
| References and questions | Source register | Answer from evidence |

Use the [slide content source](../presentation/AIOS_Software_Engineering_Slide_Content.md) for midterm visuals only. The final template governs layout. Use the notes in the editable deck and keep the diagrams available for zooming. Check the presentation device and keep the sanitized WSL output offline.

## Questions and answers

**What does PSI measure?** Time tasks are stalled due to resource contention, aggregated over a window. A current PSI average is an observation. A forecast needs a future target and causal inputs.

**What is implemented?** The service runs a collector, watchdog and dashboard as separate processes. The isolated guest connected the actuator only for bounded trials. Rust detects circular waits for enrolled mutexes. It ran on Ubuntu 26.04.1 WSL2. Show VM_RESULTS.json for the Ubuntu 26.10 kernel trials. Workload benefit and model performance remain unknown.

**How do you establish a deadlock?** Trace each waiting thread to the owner of its exclusive blocking mutex. In the bounded fixture, each of two threads holds the lock the other needs. Show both edges under Mutex evidence and explain the unknown state after expiry. High CPU or I/O pressure alone does not establish a deadlock.

**How will you avoid leakage?** Split by run or host, fit preprocessing on training, construct causal windows, and reserve a separate held-out test.

**Why compare with systemd?** Existing responses provide a meaningful baseline. Measure workload outcomes and overhead under matched conditions before claiming added value.

**What if a controller is unavailable?** Keep the action recommendation-only. Each resource requires its own capability and authorization checks.

**How is recovery guarded?** Capture the prior value for the same verified target, read back the action and restore only under a reviewed recovery gate. Six Ubuntu 26.10 trials demonstrated recovery on lease expiry or audit failure. Crash recovery needs separate evidence.

**What privacy risks remain?** Process identifiers and resource patterns can be sensitive. Restrict access and retention, omit command lines and review consent with the host owner.

**Why not use float16 everywhere?** The reported conversion reduced memory but changed values. Validate numerical range and model quality per feature before adoption.

**What is the GP1 scope percentage?** The supervisor and team must agree on a scope-based denominator. The current evidence does not support a percentage.

## Rehearsal record

Record the actual date, participants, segment times, questions, feedback and assigned changes after each rehearsal. The 26 December WSL technical rehearsal passed both live cases. Record the team delivery separately.

| Date | Speakers | Actual talk / Q&A | Question or issue | Owner and due date |
|---|---|---|---|---|
| Pending | Pending | Pending | Pending | Pending |

## Explaining the measured outcome

Open research/workload/paired.png. Read the CPU change against the observed case and then against the unmonitored default. Explain the difference in the two comparisons. In the pressure-gated arm every eligible setting stayed at its initial value. The newly qualified actuator restored all three controls during forced audit failures under load. The I/O sign reversed across boots. Explain why this favors continued observation and why a trial with an external writer is still needed.

## Explain the full RAM window

**Why did the previous improvement disappear near the end?** The old limit covered about two seconds against 4.5 seconds of scheduled work. A larger and longer memory.high change reduced reclaim pressure in the guest. The two changes were tested together.

**Why did the first candidate fail even after reducing full-window latency?** In the second guest, pair one, the competing worker completed 4,443 of 6,804 copies. This leaves 65.30%. The minimum in any one pair determines the protection check. Dividing 54,603 by 50,918 across all the jobs would hide this loss. Open the [paired rows](../../research/RAM_WINDOW_RESULTS.md).

**What does the fault test measure?** The qualifying harness injects a bad audit entry, watches the permit disappear while the jobs run and checks both the original memory.high and the cleared journal. Compare that with an ordinary expiry on the same image. One pilot tried to time withdrawal only after the workload had already drained. Keep that failure separate.

**What if the committee asks why separate processors still failed the peer budget?** A virtual processor runs when the host schedules it. Both workers still use the same memory system. Boot three, block two, shows foreground p95 falling from 1,306.002 ms to 101.678 ms while peer work fell to 77.97%. The absolute deadline and peer floor are separate. Open the [nine pairs](../../research/RAM_PEER_RESULTS.md) and [rollback times](VM_VALIDATION.md).
