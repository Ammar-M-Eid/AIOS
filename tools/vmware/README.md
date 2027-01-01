# Reproduce the Ubuntu 26.10 control trials

## Installed action audit

Run [the qualification probe](installed_trace.py) on an operator-owned **disposable**, offline Ubuntu 26.10 installation under VMware Workstation. This service interrupts the enrolled lab actor and damages a throwaway policy database. Preserve installation media, any previous trial and key custody. Reserve a new CPU-only target. No performance stress or enrollment of user processes is involved.

* Start with the installed four-account audit fixture and [independent serial witness](../../deploy/README.md#external-checkpoints-for-the-installed-observer). Require an installed ext4 root, a separate ext4 512 MiB state mount and loopback only. The final experiment used two virtual CPUs, 3 GiB and a 12 GiB boot disk. Use a fresh private authority for an empty history. Keep the same private stream across all boot trials.
* Install the application, installed_trace.py, controls.py, policy.py, persistence.py, operators.py, lifecycle.py and the installed audit and dashboard helpers under /opt/aios. Use root-owned 0644 sources and an executable 0755 locked musl release built from [the Rust crate](../../actuator/Cargo.toml). The boot probe is the only privileged test driver. Keep it outside any deployable image.
* Use role assignments from the operator fixture. Add gp1-policy and gp1-actor with their own non-login UIDs, the shared test GID, the unapproved test UID and the two separate fixture approval accounts. Enroll both lab process trees with the aios-submit supplementary group. The installed journal service requires the separate credential roles and witness profile. Add [the lab-only audit setting](../../deploy/aios-action.conf.example) to the writer through a root-owned drop-in. Confirm no ordinary observer service has a control socket, proposal path or lab group membership.
* Put the offline service profile below at /etc/systemd/system/gp1-boot-probe.service **only on that fixture**. Its UID 0 supervisor delegates the CPU controller. Place a root-owned /etc/gp1-disposable-action marker containing cpu-only and an exact public pin under /etc/aios. Enable the boot probe, observer and its dependencies. Verify every file and unit offline before starting. Keep the second serial link connected to the original witness. The probe checks the runtime environment, stops the observer collector and watcher, tests both IPC role boundaries and powers off on completion.

```ini
[Service]
Delegate=cpu
Environment=GP1_DISPOSABLE_CPU=authorized
WorkingDirectory=/opt/aios
ExecStart=/usr/bin/python3 -B -u installed_trace.py
```

The service fragment assumes the existing GP1 boot probe unit with its VMware condition, dedicated serial output, poweroff-on-failure behavior and mount ordering. When replacing ExecStart through an override, clear the prior ExecStart first. The fixture introduces exactly one control operation at a time. Each private leaf must start at 100. Preserve the host head, case receipts and proof of poweroff privately. Compare the approved serial markers with [the evidence excerpt](../../documentation/gp1-final/ACTION_TRACE_EVIDENCE.txt). Replay with the actions profile from the report. Repeating the full probe needs fresh transient runtime directories and a matching enrolled history.

## Installed audit service

Use a fresh offline [installed fixture](#installed-disk-and-offline-operator-profiles) with both ext4 disks, an empty GP1STATE volume, no NIC, no optical drive and the [four-role setup](../../deploy/README.md#installed-audit-boundary). Start from the dashboard account layout below. Add aios-audit UID 61011, aios-ledger GID 61012 and aios-submit GID 61013. Install all four service files and both tmpfiles rules. Provision a verified empty ledger before first power-on. Enable the monitor and the independent boot probe. Place [installed_audit.py](installed_audit.py) and installed_dashboard.py alongside controls.py and lifecycle.py in the application root. Point the offline probe at installed_audit.py. Start without a rehearsal checkpoint or fixture backup.

Capture one private serial file per boot in initial, verify and locked order. Keep both disks and the VM identity. Wait for the final power-down and VMware confirmation at each transition. The supervisor deliberately stalls and terminates its own writer, modifies one stopped disposable SQLite fixture and simulates operator review. Restrict this verifier to the disposable image. Never install it on a normal system.

Replay `python -B -m tools.vmware.installed_results --audit documentation/gp1-final/AUDIT_ROLE_EVIDENCE.txt` on the [allowlisted public markers](../../documentation/gp1-final/AUDIT_ROLE_EVIDENCE.txt). The guest asserts access control, acknowledgements, listener state, role ownership and chain continuity. Offline replay checks the three-stage order and rejects missing, repeated or extra lines. Keep enrollment files and private logs separate from public evidence.

## Installed read-only dashboard

The earlier three-account qualification used the service files from PR 23. A new four-account installation also needs the [journal and writer](#installed-audit-service). This applies to the earlier startup and watchdog verifiers as well.

Use [the two-boot installation](#installed-collector-and-watchdog) with a fresh state disk. Provision all [three services and the tmpfiles rule](../../deploy/README.md). Add a locked aios-dashboard UID 61009 with aios-view GID 61010, and keep its membership out of both private groups. Install [installed_dashboard.py](installed_dashboard.py) under /opt/aios and point the offline boot probe at it in place of installed_watch.py. Keep the guest offline, the initial marker absent and only the two dedicated SATA disks attached. Use separate private serial captures and wait for a clean shutdown before the second boot.

The offline probe requires the locked aios, aios-watch and aios-dashboard accounts, an aios-input and aios-report group and the aios-view group. Install the dashboard module, projection module and static HTML. Ensure the runtime snapshot directory exists through the tmpfiles configuration at each boot. The verifier stops or crashes only fixture processes and powers off the VM. Check the public allowlist with `python -B -m tools.vmware.installed_results --dashboard documentation/gp1-final/DASHBOARD_ROLE_EVIDENCE.txt`. The probe checks the process roles, URI and method behavior, inaccessible files and service recovery. Replay verifies marker order and completeness.

## Installed collector and watchdog

Start with a clean [installed fixture](#installed-disk-and-offline-operator-profiles) with both ext4 disks attached and networking absent. Follow [the role assignments](../../deploy/README.md). Use UIDs 61004 and 61006 for aios and aios-watch, and GIDs 61007 and 61008 for aios-input and aios-report. For the historical two-account trial, use the service pair at the PR 22 merge. Install both services, the detector, current package and [installed_watch.py](installed_watch.py) together with controls.py and lifecycle.py in the existing application layout. Point the disposable [boot probe](gp1-boot-probe.service) at installed_watch.py in place of installed.py. Only enable the probe inside this test VM. It stops service processes during fault injection and powers off the VM after each stage.

Use distinct serial files and wait for complete poweroff before the return boot. Keep the checkpoint, both disks and VM identity. Collect only the exact ten allowlisted lines. Run `python -B -m tools.vmware.installed_results --watch documentation/gp1-final/WATCH_EVIDENCE.txt`. The offline replay checks completeness and order. The in-guest verifier checks the live processes, access failures, recovery and persistent chain.

## Installed policy and revocation

Use a fresh isolated [installed image](#installed-disk-and-offline-operator-profiles) with ext4 root and a separate blank GP1STATE volume. Keep both attached across all three cold boots. Install the application and observer unit as in installed-v1. Replace the independent boot verifier with [aios-smoke.service](aios-smoke.service) in this disposable image only. The delegated unit starts the private test supervisor. Provision these files once before first power-on.

- Put [installed_policy.py](installed_policy.py), controls.py, lifecycle.py, persistence.py, policy.py and the locked Linux release of aios-actuator under /opt/aios alongside the observer. Build the actuator on Linux with `cargo build --release --locked --target x86_64-unknown-linux-musl --manifest-path actuator/Cargo.toml` and install the resulting static executable. Use root ownership, 0755 on the executable and read-only access for the other roles. Create /var/lib/gp1-policy on the root volume as root with mode 0755. Enroll the separate state volume through fstab before enabling the units. The service needs a serial console on ttyS0 and exclusive access to the disposable guest fixture.
- Create locked accounts gp1-policy (61001), gp1-actor (61002), aios (61004) and gp1-outsider (61005). Use separate primary groups, nologin shells and group gp1-channel (61003) for the private protocol. The fixture explicitly selects effective credentials and clears supplementary groups. Give the supervisor exclusive ownership of the delegated subtree. Enable both the monitor and smoke units. Keep optical drives and network adapters absent. The actor needs the dedicated write delegation to its CPU weight file. The root supervisor binds the protected OS directory at /run/aios-persistent on each boot. Withdrawal renames the approved file within that binding.
- Capture a separate private serial file for each cold boot. Wait for actual guest shutdown before restarting. Boot one saves approval, boot two withdraws it after a verified CPU readback and boot three attempts fresh enrollment with the approval still absent. Retain journal evidence. Keep any interrupted fixture for inspection and use fresh disks for a rerun.
- Check the ordered [public markers](installed_results.py) with `python -B -m tools.vmware.installed_results --installed-policy documentation/gp1-final/INSTALLED_POLICY_EVIDENCE.txt`. The verifier requires all three boots. Never mix this excerpt with the live-media pair.

## Persistent policy and local callers

Use a fresh copy of [the offline template](controls.vmx.template) with networking absent, a blank 512 MiB SATA scratch disk as the only disk and the matching live Ubuntu 26.10 ISO. Build a separate launcher with the current musl actuator and detector using the ordinary build_helper.py arguments plus `--policy`. The policy profile uses the [persistence guards](persistence.py). The fixture checks the disk size, blank contents on first use, label and checkpoint on return. Restrict this procedure to newly created disposable guests.

1. Boot once. Save the private serial file after guest poweroff. The monitor must report observation mode and the supervisor persists a reviewed file on the scratch disk.
2. Boot the same VM again with a fresh serial file, both optical drives connected and the same disk. Check for a new boot and run, the configuration and caller denials, bounded CPU readback, revocation and verified restoration. The supervisor simulates separate accounts using numeric credentials with empty supplementary groups.
3. Extract only the exact ordered [policy markers](installed_results.py) from both logs. Run `python -B -m tools.vmware.installed_results --policy documentation/gp1-final/POLICY_EVIDENCE.txt` on the public excerpt. Replays check transcript integrity and order. Guest assertions check permissions, the private journal, live control and boot identity.

## Installed disk and offline operator profiles

**Installed-v1** uses [the probe](installed.py) inside a dedicated headless Ubuntu 26.10 installation in VMware. Use an isolated two-core, 3072 MiB fixture with a private serial file per boot and networking disabled. Provision Ubuntu to a fresh 12 GiB SATA disk with a native bootloader, kernel, initramfs and ext4 root. The executed profile used the Ubuntu desktop minimal root, the distribution's disk GRUB build, kernel and initramfs. No launcher, optical device, root overlay, VMware guest command interface or human login is needed during the test.

Provision the [installed profile](../../deploy/README.md) with a separate labeled 512 MiB ext4 state disk on SATA port 1. The historical installed-v1 profile used the pre-split units. For a current build provision all three roles and the tmpfiles rule from the deployment instructions. Use UID 61004 for aios. Install controls.py, lifecycle.py and installed.py under /opt/aios and enable [the independent lab verifier](gp1-boot-probe.service) alongside the deployed service. The probe runs as a supervisor inside the test VM. It stores a private boot checkpoint on the OS disk, verifies the prior audit anchor, compares mount activation and process start on the same monotonic clock and requests guest poweroff. Keep the VM identity and both disks between trials. Wait for full shutdown between steps.

| Boot | Before starting the VM | Result required |
|---|---|---|
| first | Both virtual disks connected | Mount precedes a new observation run with zero retries |
| again | Same two disks | New boot and run with previous audit entry verified |
| missing | Disconnect only the scratch state device while powered off | Probe reaches boot target. No main process ever launched. No fallback content |
| returned | Reattach the very same state disk before powering on | Fresh observer plus original audit checkpoint |

Replay the exact marker lines in [the installed excerpt](../../documentation/gp1-final/INSTALLED_BOOT_EVIDENCE.txt) using `python3 -B -m tools.vmware.installed_results EXCERPT`. Keep the private OS checkpoint and individual consoles out of source control.

**Operators** uses a separate offline, live VMware guest. Follow the same launcher recipe as the storage exercise with a new disk and `--operators` instead of `--persistence`. This variant runs the scoped [operator fixture](operators.py) with three core decisions, explicit RAM and per-device I/O readbacks, full-journal trials and supervised isolated leaves. It stops only the enrolled guest actor after verification. The supervisor provisions both review principals for deterministic testing. No host cgroup, credential, review path or network interface participates. Review [the operator procedure](../../actuator/OPERATOR_REVIEW.md) before interpreting results. Replay using `python3 -B -m tools.vmware.installed_results --operators EXCERPT`.

The extended operator run also covers recovery of memory.high and a per-device io.weight entry and repeats the page-aligned actor volume exhaustion cases. Run `python -B -m unittest tools.vmware.test_results` to check both guest editions against the published excerpts. Each replay accepts only the exact marker sequence. The VM supervisor independently checked the resulting cgroup controls. Replaying a transcript validates its shape and never contacts a running actor.

## Three-boot recovery profile

Build the offline launcher using `sh tools/vmware/build.sh UBUNTU_ISO NEW_LAUNCHER --persistence`. This profile is exclusive. Use the [disposable template](controls.vmx.template), two vCPUs, 3072 MiB and a single **new blank 512 MiB** VMware scratch disk. Keep both read-only images attached. Confirm the disk path, network isolation and private serial stream before boot. Use only the dedicated offline VM. The fixture checks the smoke unit, kernel flags, hypervisor, release, network and capacity. It scans for an entirely zeroed disk before formatting. Subsequent boots require the fixture label and checkpoint. Never attach existing data or a host device.

1. Let the automatic monitor and actuator journal cases finish. Save the serial lines through the reboot request. Reuse the same scratch disk and launcher across all phases. If the Ubuntu live session ejects its desktop ISO during reboot, reconnect that same image in the guest's optical drive. Keep the launcher in the other drive.
2. Wait for a fresh boot and the armed line after the confirmed CPU lease. The fixture suspends only the enrolled actuator and opens an uncommitted sample update. Confirm the armed VM is the isolated test guest. Use Workstation Power Off on that guest within 45 seconds. Confirm the hard stop on the host. A shutdown, guest timeout or failure before arming invalidates the cut. Keep private serial evidence before restarting.
3. Start the same VM on the original scratch disk. Check the fresh boot, OBSERVE_ONLY run, database integrity, chain prefix, retained sample, pending entry and denied actor startup. Preserve unresolved evidence privately after shutdown. Each independent repetition starts with a fresh disk and distinct VM.
4. Build a reviewed transcript from the exact marker lines in [the profile](results.py). Insert the host marker VMWARE_HARD_OFF only for a confirmed hard stop between arming and the third boot. Check it with `python3 -B -m tools.vmware.results --persistence path/to/markers.txt`. The reader rejects duplicate, missing, reordered or unknown lines. Transcript replay validates the record structure. Running it alone cannot establish that a hypervisor cut occurred.

## Lifecycle and storage faults

Use the offline live guest procedure below without workload flags. The default smoke launcher now installs the [monitor unit](../../deploy/aios-monitor.service) only in the ephemeral guest overlay, creates the unprivileged aios account, and tests a private 32 MiB loop-mounted ext4 image. The CPU fault trials operate on distinct delegated sleep fixtures. The policy capacity trial uses a separate 8 MiB tmpfs. Each mount must reach zero available blocks. The actuator journal and serial evidence are outside both full mounts.

Use a fresh directory, scratch disk and private serial output for every attempt. Keep failed launches. The guest fixture first checks the launcher, VMware identity, Ubuntu release, scratch capacity, delegated unit and offline adapters. The actuator kill test preserves pending and verifies that a second invocation fails. The lab supervisor alone restores its exclusively owned leaf. Do not reuse this procedure on a shared target.

```bash
python3 -B -m tools.vmware.results --lifecycle /private/guest/aios-serial.log
python3 -B -m unittest tools.vmware.test_results
```

The lifecycle-v7 launcher provisions four accounts and expects 61 Python and 18 Rust cases. Version 6 used 58 and 18 respectively. Version 5 retains 57 Python and 18 Rust cases. Replay the older lifecycle-v4 profile with its 56 Python and 17 Rust cases. The study replay binds closeout-v3 to those counts and keeps closeout-v2 at 56 and 15 and preserves closeout-v1 at 55 and 14. The lifecycle-v2 replay additionally requires a killed SQLite writer, a nonempty hot journal and verified rollback. The lifecycle-v1 excerpt used tmpfs. Both profiles check guest suite counts, fault sequence and six original control readbacks. Historical study images retain their separate profiles. Do not publish raw output or state files.

## Paced qualification and safety review

**Paced startup passed the three-boot lab test with 12 misses in 810 requests.** All 12 fell in the first 30 requests of a burst. The concurrent split worker missed 83. Each of the nine comparisons kept both background floors. The largest T response reached 207.815 ms. The service defaults to OBSERVE_ONLY. Use the [engineering audit](../../documentation/gp1-final/SOFTWARE_ENGINEERING_FINAL_AUDIT.md), [RAM evidence](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) and [runbook](../../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md) for the current revision. Earlier checkpoints below describe their own cohorts.


## Matched trial workflow for the current branch

Use steps 1 to 5 below with the local Ubuntu 26.10 image. Append `--study` to step 1 and reuse that single launcher on three freshly created guests in sequence. Use a clean disk and unique serial file per guest. With the current study code expect AIOS_MATCHED, 45 AIOS_MATCH rows and AIOS_MATCH_PASS in each, followed by the two test summaries and final pass. Verify each run and preserve failures. For the separate memory check build a second launcher with `--study --reclaim` and a fourth fresh guest. Verify AIOS_RECLAIM_CHECK and 15 rows. Use the offline commands below in a checkout with Python 3.11 or newer.

    python3 -B -m tools.vmware.matched FIRST_LOG SECOND_LOG THIRD_LOG
    python3 -B -m tools.vmware.matched --reclaim FOURTH_LOG
    python3 -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched

[Measurements and order](../../research/matched/README.md) cover both launcher builds. The old 30-request pilot instructions below apply to revision 89f9289. Use that revision in a separate clean checkout for historical replication.

Use a new disposable x86-64 VMware Workstation guest. The launcher starts a privileged fixture and powers off automatically even on failure. Never attach an existing disk, network adapter, shared folder or physical device. Keep the serial log private. No installer or persistent Ubuntu root is needed.

1. From a clean Linux checkout with Python 3.14, xorriso, Cargo, Rust and locked dependencies available, run `sh tools/vmware/build.sh /path/to/ubuntu-26.10-desktop-amd64.iso /new/lab/launcher.iso`. Use a local ISO. The script checks equality with the tested image by SHA-256. Verify publisher authenticity independently. Use LF shell scripts. This native build recipe is an alternative to the cached extraction and static musl binaries used for the recorded run.
2. In that fresh lab folder use VMware's virtual disk manager with `vmware-vdiskmanager -c -s 512MB -a lsilogic -t 0 scratch.vmdk`. The template connects this blank disk over SATA. Copy controls.vmx.template as controls.vmx and replace UBUNTU_ISO with the absolute desktop ISO path. Keep both CDs connected at power-on. Inspect hardware before startup.
3. Run `vmrun -T ws start /path/to/controls.vmx nogui`. Wait for shutdown. The BIOS launcher uses the same kernel and initramfs plus a temporary overlay. Cloud init, the serial login and ldconfig service are masked for the live test. The service delegates CPU, memory and I/O. Root prepares the leaf, enables IOCost for the scratch disk and assigns only the selected knob to UID 61002. UID 61001 runs policy and watchdog. Group 61003 permits socket access and permit reads.
4. Check the guest version, kernel, AIOS_CONTROL_PASS, both test summaries and AIOS_LAB_PASS in a single fresh serial file. Run `python3 tools/vmware/results.py aios-serial.log`. Compare with [the recorded run](../../documentation/gp1-final/VM_VALIDATION.md). A missing marker, failed test or unreadable result requires investigation. Do not infer success from shutdown.
5. Keep failed runs separate. Use a fresh folder and disk for another trial. If the guest hangs, stop only that disposable VM and discard its state. Never transplant its delegation or IOCost configuration to the host.

Hosted CI also runs the matched replay and pilot tests. The base suite runs `python3 -B -m unittest tools.vmware.test_results` to compare the sanitized serial excerpt with VM_RESULTS.json and reject malformed cases. It does not operate VMware.

The input is an explicit, short-lived proposal against a sleeping process. The suite checks kernel state and restoration. Weight fairness, memory pressure relief, throughput and model inference require separate experiments.

## Contended workload extension

The two-argument build selects the six-control smoke suite. To reproduce the [workload pilot](../../research/WORKLOAD_PLAN.md), add `--study` after the output filename in step 1. Use an authorized offline disposable guest with the exact two-vCPU template. The scratch disk is the sole disk. The workload launcher checks its size before opening it read-only. CPU workers share the second virtual processor. The memory trial uses a 64 MiB starting memory.high to investigate relief under a constrained budget. The candidate raises it to 128 MiB. The I/O case uses direct reads. Each trial tears down its own cgroups.

A study boot takes several minutes. Inspect the serial file for one control pass, one study pass, both test summaries and the final lab pass. Run `python -B -m tools.vmware.study_results SERIAL_PATH` from the repository root. Keep output private until it has passed schema and publication review. Keep the journal and logs of failed boots in the private lab folder. A powered-off guest by itself establishes no verdict. The independent report uses 45 aggregate rows from one completed boot. Compare the paired changes across blocks, including cases where the gate declined to act.


## Guest suite provenance

The completed workload study used the optional path at 89f9289 on 26 December 2026. Boot the local study image with the documented smoke and study flags only in this isolated guest. The test image contains the offline pressure script required by test_research.py. Use Python 3.14 in the guest. Run the evidence checks in the repository checkout, which has the guest records and offline tools.

    python -B -m unittest tools.vmware.test_results tools.vmware.test_study
    python -B -m tools.vmware.check_gate
    python -B -m tools.vmware.study_chart

The pressurized recovery arm is forced so the real actuator is exercised even when all comparison arms abstain. An audit fault occurs in a disposable database only. The loaded timer spans the work interval and can include restored service. The sleeping fixture supplies the six baseline readback intervals separately. See [measured outcomes](../../research/WORKLOAD_RESULTS.md).

## Full-window memory validation

From a clean checkout build with the same verified Ubuntu 26.10 ISO, adding `--study --reclaim --ram-window` to the basic command. The --ram-window mode needs both preceding flags. Inspect the resource, device and isolation conditions above. Never use an existing system disk. The new guest mode accepts three B/D blocks plus one final loaded fault. The six expiry and watchdog checks still run first. Include the 60-second pause after AIOS_RAM_WINDOW. Each launch must use a new scratch disk, VM configuration and serial file. Wait for automatic shutdown and validate completion before the next launch.

Run the following offline after the three boots and compare paired output with [the protocol](../../research/RAM_WINDOW_PLAN.md). Preserve each complete or failed log privately. A complete window boot requires the version, six control records, three matched pairs, one loaded fault, 31 Python and eight Rust successes plus the final lab marker. Only the paired challenge uses the RAM-specific lease.

    python3 -B -m tools.vmware.ram_window first.log second.log third.log
    python3 -B -m unittest tools.vmware.test_ram_window

B and D both run the ordinary monitoring services. D steps from 64 to 160 MiB only when the two pre-windows pass. Block zero F forces the same profile and corrupts a disposable audit entry. The recovery counter uses the first observed permit absence and the first joint observation of baseline and cleared journal. A zero or very short lag is possible when polling spans both events. Compare the total lease time against the two-second fault budget as well.

### Optional peer enrollment

Append `--peer-lane` after `--ram-window` for the separate follow-up. It applies equal placement to both arms in a two-vCPU guest. The foreground, monitor, collector and actuator use CPU 0. The busy copy loop uses CPU 1. Recheck both worker masks before and after the scored burst. Abort on any difference. Counts remain uncapped. Keep this launch separate from default guest scheduling. Use the additional `--peer-lane` argument to tools.vmware.ram_window for these transcripts. See [frozen constraints](../../research/RAM_WINDOW_PLAN.md).

## Isolated guest scheduler comparison

Use the placement qualification command and append `--reserve-peer` last. Its boot settings are transient. The Ubuntu kernel uses isolcpus=domain,managed_irq,1 irqaffinity=0 nohz_full=1 rcu_nocbs=1. Enroll only when both active kernel reports identify CPU 1 and both worker affinities match. These settings apply equally to B and D. They only change the disposable guest. Compare within that enrollment.

Run `python3 -B -m tools.vmware.ram_window --peer-lane --reserve-peer` with the three public boot logs in launch order. A transcript for the first placement cannot substitute for verified domain separation. Keep the policy gate unchanged and preserve the 80 percent floor in each individual pair.

## Fresh Ubuntu 26.10 deadline comparison

Use a separate launcher for revision a0541d4 with the verified local ISO. Follow the isolation steps above with a fresh blank 512 MiB scratch disk, unique serial transcript, two vCPUs and 3072 MiB on each of three sequential starts.

    sh tools/vmware/build.sh "$ISO" "$NEW_LAUNCHER" --study --reclaim --ram-window --peer-lane --reserve-peer --deadlines
    python3 -B -m tools.vmware.deadlines first.log second.log third.log

Require AIOS_DEADLINE_BURST after live enrollment, ten rows per start, all six controls, 31 Python passes, nine Rust passes including socket restart and final lab completion. Keep raw transcripts private. B observes, D tests the previous memory lease and R adds opt-in reuse inside the participating worker after readback. F checks restoration under load. Reuse lasts at most one scored burst and gives the worker no cgroup privileges. The normal service starts in observation. See [the predeclared follow-up](../../research/RAM_WINDOW_PLAN.md) and [paired outcomes](../../research/RAM_DEADLINES.md).

## RAM tail study on the reserved guest

Follow the isolated deployment above with Ubuntu 26.10, two guest CPUs, 3072 MiB, no NIC and a new blank 512 MiB disk for each launch. Append --tail to the deadline launcher arguments. Build one image. Preserve each serial transcript privately until the validator accepts it. Require AIOS_TAIL_CHECK after AIOS_DEADLINE_BURST, nine B/R/T cases per boot in seeded order and a tenth F case at the end. Stop after three fresh boots and keep every loss.

    sh tools/vmware/build.sh "$ISO" "$NEW_ISO" --study --reclaim --ram-window --peer-lane --reserve-peer --deadlines --tail
    python3 -B -m tools.vmware.tail one.log two.log three.log
    python3 -B -m unittest tools.vmware.test_tail

The worker records scheduled offsets for issue and finish, elapsed active time and thread CPU time in nanoseconds. The serial allowlist includes job counters, clock offsets, seeds, digests and test outcomes. Ignore unrelated console output when publishing. Release offsets start at zero on each scored burst. The worker records first-touch and teardown inside the response interval. The peer job count is uncapped in all arms and lives on guest CPU 1. The reviewer must check both T/B and T/R against 80% using integer counts. See [the frozen plan](../../research/RAM_WINDOW_PLAN.md).

### Direct peer confirmation

For the second three-boot study append --direct-peer immediately after --tail. Check AIOS_DIRECT_PEER and require separate launches. Rebuild without overwriting either launcher. A working direct-mode guest records the same SHA-256 proof, request clock triples and copy counts plus peer_view, verified_bytes and copied_bytes. Only T and the forced F act on the peer opt-in. Both reference arms continue the original full slice loop. Every arm copies the same 0x5A-filled chunk into the 24 slots. The peer validates every destination byte after the timed loop. Failure aborts that guest.

    python3 -B -m tools.vmware.tail --direct-peer first.log second.log third.log

Use revision 54cf8f8 to reproduce the first treatment and separate image. See [outcomes](../../research/RAM_TAIL.md) for the second study revision. Controller enrollment remains restricted to the guest. The standard launcher has no direct peer flag.

## Enrolled two-lane checks

Use the same isolated 26.10 envelope and append --split-checks after --direct-peer on the local launcher. The frozen follow-up revision is 00ef763. All arms keep two vCPUs. All primary foreground processes use CPU 0 and competing jobs run on CPU 1. On verified T or F only, one application-owned thread also uses CPU 1 to read and hash the middle of three chunks in a second private scratch area. It has the same UID, process, authorization scope and leaf as the main thread. It has no actuator interface. The peer loses exclusivity, so examine copy retention in every pair. A burst with no lease cannot open a second mapping. Verify AIOS_SPLIT_CHECKS before the window, two mappings and 90 positive helper clock readings on every admitted T and forced F, zero helper samples for other arms, one matching digest and all restorations.

    python3 -B -m tools.vmware.tail --direct-peer --split-checks first.log second.log third.log

Read the [whole study](../../research/RAM_TAIL.md) before using these data. This treatment needs an enrolled application capable of independent reads and ordered verification. The normal service starts in observation mode.

The three series use distinct orders and marker combinations. Keeping --direct-peer without --split-checks reproduces the cooperative copy comparison. Every T and loaded F in both modes must use the view, even if the foreground declines the lease. The copy loop has no policy socket or cgroup authority. Treat an assignment count as completed 4 MiB payloads and disclose that memoryview changes the copying implementation.

### Verify helper placement and recovery

Use a separate output file for each optional lab profile. For the helper series the full build line from the repository root is

    sh tools/vmware/build.sh "$ISO" "$NEW_IMAGE" --study --reclaim --ram-window --peer-lane --reserve-peer --deadlines --tail --direct-peer --split-checks

A response is late if it completes over 25 ms after its scheduled release. The foreground checksums parts 1 and 3. Its bounded helper reads and hashes part 2. Confirm the three ordered digests, the helper CPU samples, every peer count, and the six-second lease readbacks. A different replication may abstain. Count every abstention. On a loaded fault check the original 64 MiB setting at burst end and the permit loss interval separately. The signed-off configuration is opt-in and uses application cooperation. The dashboard provides no actuator interface.

## First-response qualification

Use launch source 6a2efc0 on the isolated guest template and a new output. Append --startup after --split-checks. This explicit profile keeps the lease policy fixed between R and T and gives each the same direct peer and two lanes. Previous R and earlier private-mapping transcripts have distinct markers.

    sh tools/vmware/build.sh "$ISO" "$NEW_ISO" --study --reclaim --ram-window --peer-lane --reserve-peer --deadlines --tail --direct-peer --split-checks --startup
    python3 -B -m tools.vmware.tail --direct-peer --split-checks --startup first.log second.log third.log

Require AIOS_STARTUP_CHECK between AIOS_SPLIT_CHECKS and AIOS_RAM_WINDOW. Store a new allowlisted transcript for each boot. Verify the two histories of eight, all 90 releases and the forced loaded error. B uses 270 timed mappings without a threshold change. R records workspace 4 on admission. T and fault case F record 5 after readback. Lease denial keeps workspace 0 and retains the whole scored burst. The helper thread begins in the first scored request and closes in the final request. Both controls run without time or job caps on the peer. The monitor, requester and primary stay on guest CPU 0. The helper shares guest CPU 1 with the competing process. No default policy or launcher enables the new worker.

Recheck every tuple against the guest-relative release index. Clocks include release delay, setup and teardown. Reject a setup or teardown duration larger than the enclosing execution. Check job retention by comparing five candidate counts with four times each matched denominator. A favorable average cannot override a block loss. Inspect [the timing analysis](../../research/RAM_STARTUP.md) and [replay checks](test_startup.py). Models stay deferred.

### Bounded read confirmation

Use launcher source fbe39f5 with a separate output image for the three fresh Ubuntu 26.10 guests. Keep the settle interval, start order, 512 MiB scratch disk, guest profile and forced rollback from the preceding study. Use the local base ISO. Keep the serial logs private and record only the approved synthetic evidence. The image must emit AIOS_TILED_CHECK after AIOS_STARTUP_CHECK. Only T and the loaded fault use workspace 6 on verified admission. For each 4 MiB slot, eight 512 KiB reads feed one incremental digest. The two lanes use one MiB in total. Setup and shutdown remain charged.

    sh tools/vmware/build.sh "$ISO" "$NEW_ISO" --study --reclaim --ram-window --peer-lane --reserve-peer --deadlines --tail --direct-peer --split-checks --startup --tiled
    python3 -B -m tools.vmware.tail --direct-peer --split-checks --startup --tiled research/ram-window/tiles/boot-{1,2,3}.txt
    python3 -B -m unittest tools.vmware.test_startup
    python3 -B -m tools.vmware.startup_report

Run the brace expansion in Bash. Omit --tiled and use the startup directory for the rejected experiment. Compare the two summary.json files independently. Inspect clock_overlaps for diagnostic thread CPU samples that exceeded the previous service bound. [Validation amendment and scores](../../research/RAM_STARTUP.md).

## Paced startup candidate

The [tiled study](../../research/RAM_STARTUP.md) recorded 26 misses. Twenty occurred on two opening bursts. Setup took under 2 ms on both. CPU contention is a hypothesis. Read the paced qualification above.

This opt-in experiment changes the cooperating background worker only after the tiled foreground workspace is authorized for T or the loaded fault F. After each four complete 4 MiB copies it requests a pause of at most 250 microseconds, capped by time remaining in the first 500 ms. Linux may resume it later. This may reduce peer throughput. Both 80% per-block floors remain mandatory. B and R keep their original behavior. The default service and all historical profiles retain their previous settings.

Use only the approved isolated guest procedure above. Prepare three images from the same revision and base ISO. Boot each once in B, R, T opening order with fresh scratch media. Within a boot rotate the opening arm across the three blocks. Keep every run, including failures. Save the three redacted serial records separately. The worker variants, their opening order and pacing form a new cohort. Comparing these runs to historical runs alone cannot establish causation.

```bash
for arm in B R T; do
  sh tools/vmware/build.sh "$ISO" "paced-$arm.iso" --study --reclaim --ram-window --peer-lane --reserve-peer --deadlines --tail --direct-peer --split-checks --startup --tiled --paced="$arm" || exit 1
done
# After the three independent runs
python3 -B -m tools.vmware.tail --direct-peer --split-checks --startup --tiled --paced paced-{B,R,T}.txt
```

The f28dadd transcripts require 41 Python and 9 actuator tests. The closeout-v1 launcher requires 55 Python and 14 actuator tests. Replay also requires the paced marker, positive pause counts on admitted T/F and zero elsewhere. The report preserves the original 25 ms deadlines, 90 releases at 50 ms spacing, proof of equal work and recovery checks. It includes the maximum issue delay for the first ten scheduled releases and the primary thread's run-queue wait from the first issue through the tenth job. The latter can span more than 500 ms. Missing or non-increasing counters yield null. The helper and host scheduler are outside that counter. The existing acceptance rules still require fewer than 25 total and fewer than 22 early misses, plus improvements against concurrent R and the existing p95 and peer checks. Use the paced profile only in the registered lab. Keep the split reader available for replay.


## Replay the qualified paced study

Use the [qualified trial records](../../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md). For exact workload reproduction build the parent guest release at f28dadd in a separate clean checkout. It reported 41 Python and nine actuator cases. The closeout-v1 smoke suite reports 55 and 14. Historical transcripts retain their original counts and markers.
