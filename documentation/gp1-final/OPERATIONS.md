# AIOS installation and demonstration guide

## Current coverage at closeout

For current code use the [build report](SOFTWARE_ENGINEERING_TEST_REPORT.md), [requirements verification](SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv) and [operator procedure](SOFTWARE_ENGINEERING_RUNBOOK.md). The [paced cohort](RAM_STARTUP_FINAL_RESULTS.md) missed 12 of 810 deadlines. The split series retains 25 of 810 as its historical result. The earlier sections below remain tied to their respective revisions.


Project target Ubuntu 26.10. Use tools/vmware/README.md only for isolated validation. The six measurements in VM_RESULTS.json cover expiry and watchdog rollback. Keep the defense launcher separate from this procedure.

Build 23b6a4f. Use a private, single-user Linux guest. The service reads live host and process counters. The optional cycle example uses two real threads in a disposable application. It affects only its own locks.

## 1. Build and verify
Use current stable Cargo and Rust with a Linux linker and Python 3.10 or newer. Run from the repository root. The detector has no external crates. The separate actuator needs the locked libc dependency. Prepare the cache before going offline.
    cargo test --locked
    cargo build --release --locked
    install -m 755 target/release/deadlock gp1_demo/deadlock
    cargo test --locked --manifest-path actuator/Cargo.toml
    cargo build --release --locked --manifest-path actuator/Cargo.toml
    python3 -B -m unittest discover -s tests -v

## 2. Run the live discussion
On this Windows workstation use PowerShell in the cloned repository. Run each command separately. Open the printed URL in the browser after startup. The observer exits automatically.
    ./tools/defense.ps1 -Cycle -Seconds 90
    ./tools/defense.ps1 -Seconds 30
On an ordinary Linux account the equivalents are
    python3 -B -m gp1_demo.defense --cycle --seconds 90
    python3 -B -m gp1_demo.defense --seconds 30

Open http://127.0.0.1:8765. Start with Mutex evidence. Each row shows a waiter and current owner. Read the two reciprocal rows aloud. Inspect Processes and Pressure & quality for live CPU, memory, PSI and device rates. Open Activity log to show the diagnostic change. Return to Mutex evidence before the final nine seconds. The publisher exits and the five-second validity period expires. Unknown means the application is no longer reporting. Check the console verification after shutdown. Run the ordinary session to show how the verdict changes without a cycle.

If a port is occupied, add -Port 18767 in PowerShell or --port 18767 in Linux. If startup fails, check the Rust binary, execute permission and guest support. A missing detector cannot establish absence of a cycle. Never elevate the observer to get more telemetry.

## 3. Observe without the demonstration workload
The service command runs the collector, a watchdog process and an HTTP process. With no PID supplied it samples itself and the guest. Use --pid only for processes you are authorized to observe. Run these commands in one Linux shell.
    state=$(mktemp -d)
    python3 -B -m gp1_demo.service doctor
    python3 -B -m gp1_demo.service run --home "$state" --count 60
    python3 -B -m gp1_demo.service verify --home "$state"

The dashboard closes when collection ends. A continuous run omits --count. Stop with Ctrl+C. A fresh directory avoids mixing sessions. The short defense launcher deletes temporary state on exit. The service command keeps the named state directory. Protect it and agree retention before use. Never publish raw exports. Loopback can be accessible to other local accounts.

## 4. Operations and recovery
The collector obtains an exclusive local lock. The watchdog checks the audit chain, run identity and freshness. A missing heartbeat or old frame degrades the displayed status. Loss of a companion terminates collection. A broken chain requires investigation. Preserve the affected directory privately, start a fresh observation session and compare evidence against the last trusted copy. Never silently replace a damaged audit store.

For a non-installing systemd syntax check, stage the unit on a Linux filesystem.
    stage=$(mktemp -d)
    install -m 644 deploy/aios-monitor.service "$stage/aios-monitor.service"
    systemd-analyze verify "$stage/aios-monitor.service"
The staged verification completed successfully. The deployment unit expects a dedicated aios user, code at /opt/aios and private state managed by systemd. The optional placement example is inactive. Review topology and capacity before considering it.

## 5. Integration and safety
The model handoff is file-based. With explicit --export, features.json is replaced atomically with the latest version, run, boot, monotonic time, UTC time, host, quality, processes and omitted count. A proposal must match the previous run and timestamp and contain only version, run, mono_ns, pid, start_ticks, resource and value. Inputs are bounded and expire. Normal run mode can only recommend. The separate lab collection path requires an explicit socket, proposal and one PID. No AI model is bundled.

Review actuator/README.md before any isolated experiment. The Rust adapter accepts only a delegated lab group and a distinct policy identity. It supports cpu.weight, memory.high and device-specific io.weight. No io.max adapter is supplied. A two-second lease and ten-second cooldown do not eliminate crash risk. A pending journal blocks restart. Do not clear it until an authorized operator has verified identity, current values and recovery.

## 6. Replaying the workload evidence

Use research/workload/MEASUREMENTS.md and the offline checks in tools/vmware/README.md for the workload discussion. The study uses separate guest-only settings. The standard service remains in observation mode. The completed boot verified journal clearance and settings after injected audit faults on busy targets. A lost actor or an external writer still needs operator review.

Study reproduction requires an explicit --study launcher build using tools/vmware/README.md. For an offline rehearsal open research/workload/paired.png. The live case uses a fresh guest and a disposable read-only scratch target. Do not apply these settings to the presentation host.

## 7. Verify the longer comparisons offline

From the checkout run the following commands. The replay validates the published measurements without a guest or elevated permissions.

    python3 -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched
    python3 -B -m tools.vmware.matched --reclaim research/matched/reclaim.txt

Open research/matched/pairs.png and research/MATCHED_RESULTS.md. The revised gate operates inside the disposable guest study. All three original two-second supplemental leases worsened full-window latency. Leave the service in observation mode and use the VM runbook only for approved isolated sessions.

## 8. Run the RAM evidence check

Run these offline from the repository in Python 3.11 or later.

    python3 -B -m unittest tools.vmware.test_ram_window
    python3 -B -m tools.vmware.ram_window research/ram-window/boot-1.txt research/ram-window/boot-2.txt research/ram-window/boot-3.txt

Read research/RAM_WINDOW_RESULTS.md. Inspect all nine background ratios and the separate pilot. Require 167772160 at the end of every admitted D burst and 67108864 after expiry. The loaded F fault must show 67108864 at both checks. Compare the time from applied readback to recovery and the shorter polling interval after permit loss.

Only the authorized isolated launcher selects the six-second RAM profile. Stop after a stale permit, identity change, unresolved journal or mismatched readback. Preserve the evidence. An operator must check ownership and current state before manual recovery after a crash.

For the second scheduling condition change directory to research/ram-window/peer only when reading the records. From the root use the command below.

    python3 -B -m tools.vmware.ram_window --peer-lane research/ram-window/peer/boot-1.txt research/ram-window/peer/boot-2.txt research/ram-window/peer/boot-3.txt

The peer is continuously runnable on CPU 1. Only a trusted guest enrollment can start this paired lab. Both arms enrolled in this condition share the same CPU assignment. If a worker loses its placement, fail the run and investigate. Document each complete series independently.

## 9. Defense checks after the observer review

Run python3 -B -m gp1_demo.service doctor as an ordinary user. Check cpu, memory and io pressure channels, verify the shipped Rust binary is executable, then run the finite cycle and clean cases in sequence on a free loopback port. An unreachable system yields an offline projection and clears the inspection panel. A missing pressure file fails the demonstration preflight. A zero measurement is valid. A warmup counter needs another sample.

Read the collector field and sample_fresh separately in /api/status. A finite collector records a clean stop. A failed companion records failure. Old samples become stale independently. A rejected proposal keeps the target at LEAVE and stores a reason with the local run and window. A watchdog storage error prevents permit refresh and emits a bounded diagnostic. Only the dedicated operator can investigate state after an uncertain restoration.

## 10. Verify the enrolled processor case

Actor and launch revision 2a60976 added a Linux CPU reservation to three individual guest starts. The work kept three observation-policy comparisons per guest with randomized order and no capped worker. The kernel reported that CPU 1 was excluded from load balancing and enrolled for full idle tick suppression on each boot. The workload checked each worker before and after every scored burst.

With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. The reserved guest profile cleared the fixed criteria on this host. In boot 1, block 3, the competing worker completed 6,990 of 8,593 baseline copies. At least 6,875 completions were needed.

All nine loaded audit faults restored in 888.34 to 997.99 ms after observed application. The monitor observed permit loss to recovery in 0.21 to 76.68 ms. The 54 idle CPU, RAM and I/O expiry and watchdog cases restored their settings. The six-second RAM profile covered the complete request train for all admitted cases. Watchdog readback was verified independently of the response clock. This environment covers three guest restarts per profile on one physical host. The default system remains in read-only mode. Use research/RAM_RESERVED_RESULTS.md for the latest pair counts, journals and peer budget.

The Rust socket restart test was added after the scored launchers were built. It passed under WSL in a nine-case actor test. Repeat that start path on the presentation appliance before issuing a new lab enrollment.

## 11. Replay the deadline series

The new launcher a0541d4 passed 31 Python cases and nine Rust actuator tests on each guest, including socket restart. Run the offline comparison from the repository root in Bash. Its earlier reserved reference uses a separate three-guest history. The updated arm missed 120 of 810 deadlines and the weakest peer completed 7,287 of 8,058 copies. A loaded audit fault must return memory.high to 64 MiB and clear the pending journal before two seconds. Inspect every block in research/RAM_DEADLINES.md.

Only the enrolled guest worker cooperated. After the Rust actuator verified a 64 to 160 MiB memory.high lease, the foreground reused a 4 MiB mapping across the scheduled burst. Ordinary service stays in observation mode. Compare summary.json with the output below. The validator reads three transcripts, checks rollback, digests, placement, seeds and mapping counts, then scores each floor before rounding.

    python3 -B -m tools.vmware.deadlines research/ram-window/deadline/boot-{1,2,3}.txt
    python3 -B -m unittest tools.vmware.test_deadlines

## 12. Replay the three request studies

The validator recomputes every count from guest-relative monotonic clocks and verifies the fixed scratch digest, randomized order, policy inputs, placement and loaded rollback. Check every T job count against B and R with 5T >= 4B and 5T >= 4R. Archive ordinary and forced recoveries separately. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

    python3 -B -m tools.vmware.tail research/ram-window/tail/boot-{1,2,3}.txt
    python3 -B -m tools.vmware.tail --direct-peer research/ram-window/direct/boot-{1,2,3}.txt
    python3 -B -m tools.vmware.tail --direct-peer --split-checks research/ram-window/split/boot-{1,2,3}.txt
    python3 -B -m unittest tools.vmware.test_tail


The updated profile requires the same local ISO and a cooperating lab workload. Use the direct copy and split checks only in this isolated guest. The enrollment owner adds both opt-ins after the deadline and tail profiles. All three launches require the synthetic scratch digest, 270 mappings on abstention, two mappings on enabled T, a complete copy footprint and nine positive T decisions for this record. A different replication may abstain. Count each abstention. Verify expiry and recovery even when background work exceeds both comparators.

## Replaying application startup

The enrolled foreground reader uses one helper to hash the middle slot of each request. Two reusable 512 KiB buffers replace two 4 MiB buffers. Each original slot feeds eight sequential reads into a single digest. Each block still verifies 270 ordered 4 MiB hashes. The first request pays for construction and first touch. The last pays for shutdown. The uncapped background loop shares guest CPU 1 with the helper.

Use the authorized Ubuntu 26.10 guest template offline. Append --startup after --split-checks for the first cohort and append --tiled for the confirmation. Replay the allowlisted serial files using tools.vmware.tail in the exact recorded mode. Follow tools/vmware/README.md for commands. Check the permit, readback, close and loaded restoration before interpreting latency. Preserve refusal as a whole measured burst. Stop on a missing proof, recovery record or changed release count. The tiled study failed with 26 misses. Keep the previous reference.
