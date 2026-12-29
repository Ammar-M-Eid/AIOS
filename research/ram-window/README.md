# RAM lease evidence

## Current coverage at closeout

For current code use the [build report](../../documentation/gp1-final/SOFTWARE_ENGINEERING_TEST_REPORT.md), [requirements verification](../../documentation/gp1-final/SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv) and [operator procedure](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md). The [paced cohort](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) missed 12 of 810 deadlines. The split series retains 25 of 810 as its historical result. The earlier sections below remain tied to their respective revisions.


**Ubuntu 26.10 RAM startup still missed 26 of 810 deadlines.** The smaller buffers cut median first response from 43.64 to 15.40 ms across the archived and fresh series. Seven of nine first requests met 25 ms. Early misses rose from 22 to 26. The two opening bursts on boots 2 and 3 accounted for 20 losses. All 540 later requests met their deadlines.

The candidate retained at least 88.46% of the previous worker's copies and 122.69% of observation in every pair. The median block p95 was 12.58 ms. The previous worker recorded 21 early and 81 total misses on the same three boots. The candidate failed both historical deadline targets and the paired early target. Keep the previous worker as the reference. The rejected general queue missed 75 deadlines on three separate boots.

[Boot-by-boot study](../RAM_STARTUP.md) | [Results PDF](../ram-window/RAM-startup.pdf) | [Recomputed counts](../ram-window/tiles/summary.json)

[Scored outcome](../RAM_WINDOW_RESULTS.md) · [Protocol](../RAM_WINDOW_PLAN.md) · [VM instructions](../../tools/vmware/README.md) · [Actuator](../../actuator/README.md)

Run from the repository root with Python 3.11 or newer. These operations only read approved aggregate records. Report generation requires ReportLab.

    python3 -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched tools.vmware.test_ram_window
    python3 -B -m tools.vmware.ram_window research/ram-window/boot-1.txt research/ram-window/boot-2.txt research/ram-window/boot-3.txt
    python3 -B -m tools.vmware.ram_report

The printed summary should equal [summary.json](summary.json). The report command rebuilds the [two-page review](RAM-window.pdf). Inspect the [pilot record](pilot.txt) separately. The validator rejects it because the loaded fault failed the timing assertion and the guest stopped before suite completion.

## Protected peer series

Use the [dedicated CPU enrollment](../RAM_PEER_RESULTS.md) separately. The worker threads and monitor have identical CPU assignments in both arms of each pair. The two-second ordinary lab stays separate. Both scored profiles use the same six-second Rust memory profile.

    python3 -B -m tools.vmware.ram_window --peer-lane research/ram-window/peer/boot-1.txt research/ram-window/peer/boot-2.txt research/ram-window/peer/boot-3.txt

See the [peer report](peer/RAM-window.pdf) and [peer job matrix](peer/summary.json). Replay requires an explicit enrollment marker and front_cpu=0 with peer_cpu=1 in every row. The offline tests enforce separation of the two scheduling conditions and reject missing or altered settings. [Evidence tests](../../tools/vmware/test_ram_window.py).

## Evidence contract

Each boot contains six AIOS_RESULT root checks, one public order seed, six scheduled cases, one forced failure and completion markers. The serial allowlist includes operating system and kernel versions, scrubbed numeric rows, mode markers, test summaries and a Rust watchdog test verdict. Complete serial logs and disks stay private. Restart order depends on the low 31 bits of the Linux boot identifier XORed with the experiment seed. The validator replays resource shuffling before drawing each memory arm order.

- B and D are separately randomized in each block. B remains at 64 MiB. D uses 160 MiB if its two completed pre-windows pass the service and pressure thresholds. Block zero F forces a request and alters the private audit fixture. Both background and foreground keep running during the watchdog check.
- pre and work use [the matched dictionary](../matched/README.md). Full p95 covers all 90 scheduled responses. Each missed deadline includes queue delay. Every completed background slice copies 4 MiB in its own 96 MiB allocation. Counts use the scheduled duration. The rival stops after the current copy. Measure retention as D divided by B for its own pair. Never pool peer counts to waive a failing pair.
- prior, setting, end_setting and restored are memory.high readbacks in bytes. The normal D case checks the increased value before and after the burst. It waits for baseline readback and removal of the pending file. The journal must show verification and completed restoration. F additionally requires an absent permit and interrupted outcome. The qualification program checks log details before printing each row.
- decision_ms measures eligibility calculation through readiness, including service handling when selected. end_ms uses the same monotonic origin. lease_ms starts at the first observed elevated setting. The normal poll ends at the return of both baseline and journal clearance. For F a thread observes these during the workload. revoke_to_restore_ms starts when the thread first sees the missing watchdog permit. The loaded loop polls about every 25 ms and the actor polls health at 100 ms. The measurement clock resolution differs from the sampling interval.
- The working-set high events and peak are foreground quantities. Each alert applies to a leaf group. memory.high remains a throttling threshold. Background job counts do not describe background tail latency. The foreground deadline measures include all scheduled work from the foreground start. A separate with_setup_pct estimate shifts every response by its own arm's decision delay with a fixed hypothetical arrival schedule.

The [original memory test](../matched/README.md) used different settings and three 12 MiB observation blocks on one host. Keep the original, failed qualification and scored boots distinct. Shell commands assume a private offline checkout. No actuator, credentials or raw serial output are required for replay.

## Decision after all six scored starts

[Default scheduling](../RAM_WINDOW_RESULTS.md) and [separate worker CPUs](../RAM_PEER_RESULTS.md) each improved full-window p95 in nine pairs. The minimum peer ratio was 65.30% for the default and 77.97% for the separate placement. Both miss the hard per-pair floor. The first series contains one abstention. The engineering attempt remains incomplete. A successful offline verification preserves its adverse outcome and the four flag combinations.

## Revision record

Pilot 2961c95. The first full series used cca7cce. The separate profile used 181e2da. The Rust binary and eight Rust actuator test cases were common to both images. All used the same verified local ISO and read-only access during measured jobs. The [builder](../../tools/vmware/build.sh) checks the distribution digest. Both auxiliary launchers came from cached, verified kernel and initrd extraction and the musl target. Media fingerprints identify the original launches. Local builds can differ because of timestamps and compiler choices.

| Mode | Local launcher SHA-256 | Transcripts |
|---|---|---|
| Revised timer | bc44de31453ddeda3b231b752c5d00392d5102aa18c9cfedcc0f8b5f198ed72c | [First](boot-1.txt), [second](boot-2.txt), [third](boot-3.txt) |
| Separate guest CPUs | c469aa91e7b2f4b39d532ad68a2734a2d389d9333197f50912a25e7303900b8f | [First](peer/boot-1.txt), [second](peer/boot-2.txt), [third](peer/boot-3.txt) |

The RAM job log contains aggregate response counts and quantiles. The parser replays the gate, validates setting and restoration, tests the expected block order and checks six control records per guest. Individual arrival timestamps and individual permit reads stay private. Verify that the minimum peer outcome agrees with the raw jobs and check the explicit pass boolean. A workflow success means the evidence checks passed. The performance result has a separate pass field.

## Kernel reservation follow-up

[The final profile](../RAM_RESERVED_RESULTS.md) adds guest scheduling-domain isolation before policy sampling. There are three separate series and one incomplete engineering boot. Use 2a60976 for the kernel profile. Compare with the [frozen criteria](../RAM_WINDOW_PLAN.md) and verify both observation and policy groups in every transcript.

    python3 -B -m tools.vmware.ram_window --peer-lane --reserve-peer research/ram-window/reserved/boot-1.txt research/ram-window/reserved/boot-2.txt research/ram-window/reserved/boot-3.txt

[Kernel data](reserved/summary.json) · [Latency and work](reserved/RAM-window.pdf) · [First](reserved/boot-1.txt) · [Second](reserved/boot-2.txt) · [Third](reserved/boot-3.txt)

The shared launcher had SHA-256 cd8d23cc8063db360c1ab2c38d2d1ce3d97caf2a237c9c1248dbfd3ba273347d. Every actor in these nine boots came from the eight-case bundle. After those images were frozen the Unix endpoint restart check added a ninth Linux component test. Keep the machine verdict and its actual test markers. The parser rejects a nine-case claim without the restart result. Include the corresponding test name in any future excerpt from that build.

## Deadline comparison

Replay the three new B/D/R guest logs from the repository root. The historical reference is reconstructed from the reserved directory. [Results and scope](../RAM_DEADLINES.md) include the concurrent treatment and all fault checks.

    python3 -B -m tools.vmware.deadlines research/ram-window/deadline/boot-{1,2,3}.txt
    python3 -B -m unittest tools.vmware.test_deadlines

Compare parsed JSON with [the saved summary](deadline/summary.json). Use Bash for brace expansion or list the three files individually in boot order.

## Tail study

Use [the case-by-case study](../RAM_TAIL.md) and [the handout](RAM-tail.pdf). All three profiles use their own comparator counts. Use python3 -B -m tools.vmware.tail_report to rebuild from source with ReportLab.
