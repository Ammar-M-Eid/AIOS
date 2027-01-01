# Closeout test report

## Installed cross-service action audit

**1.7.1 passed in the supervised CPU lab.** The qualifying run booted Ubuntu 26.10 under VMware Workstation from installed ext4 with separate mounted state. Only loopback was available. The account-isolated observer had no permit. A separate root-owned guest qualification unit delegated one private CPU leaf at a time to the unprivileged lab actuator. Only that test leaf changed. The control was cpu.weight, starting at 100 and temporarily set to 150.

[Installed assertions](../../tools/vmware/installed_trace.py) · [Wire and transition checks](../../gp1_demo/action_trace.py) · [Authorized recovery](../../actuator/src/recovery.rs) · [Ordered public excerpt](ACTION_TRACE_EVIDENCE.txt)

| Requirement evidence | What the guest asserted |
|---|---|
| Authentication and input validation | The writer committed six distinct denial IDs for two peers with socket access under the wrong UID and four malformed operations. The actuator separately rejected three unapproved callers and two invalid requests with no initial write. The outsider blocked by directory permissions never reached the listening process. |
| Decision and attempt | For each of three distinct incidents the writer joined the policy candidate and submitted lease to the authenticated actuator. The probe checked the submitter and actor UIDs, the same run and monotonic input window, the incident ID, the policy chain and the actuator journal. The writer matched PID, start ticks, control and value before the write. |
| Verified expiry | The actor recorded the prior value, attempted a CPU lease, verified 150, then restored 100. The independent probe read the leaf and checked the pending file had cleared. |
| Failed health gate | Deliberate damage to the disposable policy database invalidated its local chain. The watchdog withdrew the permit. An independent journal retained the earlier request and the actor’s verified fallback to 100. The damaged database failed verification as expected. |
| Interrupted actor and privileged review | The fixture killed only the guest actor after its verified write. It kept the target alive. At least seven refused approval attempts stayed under the original lease ID. Tests included missing, single, duplicate, mismatched, stale and role-conflicting approvals. Independent fixture accounts then approved fresh evidence. The probe checked the same case, both UIDs, captured value, final readback of 100, durable receipt and pending removal. A replay failed. |
| Independent history | After a writer restart the guest verified the entire chain, challenged the original external authority and confirmed the exact head. The host advanced from 147 to 196 during qualification. The host database passed integrity checking with 197 unique heads including genesis. Prior trials share this private stream. |

Initial setup exposed an incomplete package copy, misplaced service delegation and an expiry harness that expected policy withdrawal. A failed in-place fixture update produced ext4 errors. The disposable root was reprovisioned before the host admitted any guest events. A separate trial caught a probe that expected the deliberately damaged policy store to pass verification. Subsequent checks require that store to fail and the writer-owned chain to verify. The final run used a CPU-only service delegation and located the state volume by mount source. It checked new claims by target and amount and required readbacks for all three closures. A service reload warning appeared during restart. The restart completed and the authenticated check succeeded.

The probe independently performed the live checks. Replay verifies the public excerpt for order and completeness without exposing private credentials, approval files, hashes, guest identifiers or raw serial output. Run from the repository root.

    python -B -m tools.vmware.installed_results --actions documentation/gp1-final/ACTION_TRACE_EVIDENCE.txt
    python -B -m unittest discover -s tests -p test_action_trace.py -v
    python -B -m unittest tools.vmware.test_results tools.vmware.test_witness

Linux userspace checks in WSL passed 72 application tests, 78 tooling and review checks, five signed receipt tests, 18 actuator tests and four detector tests. Rebuilt the locked musl release for the guest. A four-sample Linux observer smoke run completed. The lifecycle-v9 suite expects 72 application tests and retains v8 replay for archived evidence. The live action run used its dedicated installed probe.

GP1 qualification covers local service credentials and controlled Linux file-owner approvals. The actor supplies requester and approval evidence after kernel identity and file checks. A signed audit head binds the accepted record. It cannot prove honesty of a compromised privileged process. These tests establish neither human identity assurance nor deployment approval. No general performance, production memory or I/O action, or new RAM benchmark is claimed.

The scoring revision was [f28dadd](https://github.com/Ammar-M-Eid/AIOS/commit/f28dadd062db6af69454a7c9e4f5d25d8e96100c). The software branch follows the [normal PR 15 merge](https://github.com/Ammar-M-Eid/AIOS/commit/5d7812d23396f2237125b561ff95def5cdb0343f). The [Linux check after merge](https://github.com/Ammar-M-Eid/AIOS/actions/runs/52395333908) passed. Historical fixture counts belong to their own source revisions.

## Installed incident and checkpoint

The disposable VMware Workstation fixture booted installed Ubuntu 26.10 from an ext4 virtual disk four times. It used a separate sample volume, four service accounts, loopback only and OBSERVE_ONLY. COM1 carried probe output. COM2 connected the writer to an independent Windows process through a local pipe. Only the public verification key entered the guest. This run extends the installed audit writer baseline. [Guest probe](../../tools/vmware/installed_incident.py) ط¢آ· [Host operator](../../tools/vmware/witness_host.py) ط¢آ· [Public evidence](INCIDENT_CHECKPOINT_EVIDENCE.txt)

| Cold boot | Intervention | Observed result |
|---|---|---|
| Trace | Suspend the watchdog main process after healthy admission, then continue it. | One ID linked four ordered events, monitor UID, run, sample times, status and audit API. Each sequence and digest matched its ledger row. The observer denied control and recorded fallback. Recovery used a fresh sample. |
| Offline | Pause replies on the host while retaining the connection. | Three queries went unanswered. No admission socket, local fallback, spurious conflict latch or sequence advance. Both heads stayed at 16. |
| Resume | Restart the host process with the same database and key. Verify the prior hash and new run. Quiesce services and replace the entire journal with an earlier valid database. | Admission resumed. Both heads reached 21. The prefix passed local verification. The authenticated disagreement latched denial before listening. |
| Review | Cold boot with denial retained. Archive the latch and retry the old database. Preserve it, restore the known backup and confirm its exact head independently. | A second authenticated conflict recreated the latch. After review the observer advanced under a new run without a permit. The host database passed integrity checking with 27 distinct heads from genesis through 26. |

The initial stop test read a still-valid cached response. The probe now waits for expiry. A second trial captured sequence 15 before shutdown committed the witnessed stop at 16. Offline inspection identified the one-event difference. The final fixture stopped producers and checked the settled head before the outage. Each trial used a separate authority. The four qualifying boots shared one persistent installation and authority.

Run `python -B -m tools.vmware.installed_results --incident documentation/gp1-final/INCIDENT_CHECKPOINT_EVIDENCE.txt` to check the exact ordered excerpt. This validates public markers. The private guest probe checked actual frames, API responses and hashes. The host operator checked the database and counted paused requests and conflicts. Raw transcripts, identifiers, channel names and key material stay private.

Unprivileged Linux ran 66 application tests and five real-key receipt tests plus a four-frame smoke run. Windows ran the same 66 application tests with 18 platform skips and all five receipt tests. The portable tests exercise transition ordering, changed evidence, separate episodes, diagnostic ambiguity, wrong predecessors and persistent heads. Signed tests cover lost acknowledgments, stale receipts, different trust keys, a local-only tail and a different valid history at equal length. The live VM exercised prefix substitution. Earlier installed writer evidence covers event modification. The separate laboratory lease path retains its original run, evidence window and target identity. No resource control ran during the four boots.

## Installed audit writer

On the PR 23 baseline plus this revision, an offline Ubuntu 26.10 installation ran three cold boots on one VMware VM. GRUB, kernel and initramfs ran from a persistent 12 GiB ext4 system disk. A separate 512 MiB GP1STATE disk held samples. The writer kept its own directory on the OS filesystem. The VM had two virtual CPUs, 3072 MiB, only loopback and no optical media. No collector or dashboard received an actuator endpoint. [Provisioning](../../tools/vmware/README.md#installed-audit-service) | [Boot verifier](../../tools/vmware/installed_audit.py) | [23 serial markers](AUDIT_ROLE_EVIDENCE.txt)

**Two preparation failures.** The unauthorized-peer probe initially got a connection reset because the server closed with unread data. The writer now drains a single bounded packet and checks the kernel UID before decoding it. A supervisor review also found that the stopped service's old socket name could survive until after validation. The final build takes the exclusive lock, checks directory ownership and protection and removes its own stale socket before checking the ledger. Only the fresh installation with both corrections supplies these results. The earlier outage trial also demonstrated a restart but is excluded from the qualification transcript.

| Boot and check | Observed outcome |
|---|---|
| All three boots | Four live systemd main processes had separate UIDs, zero effective capabilities and NoNewPrivs. Only the writer credentials opened the audit file for writing and could write its directory. The watchdog opened it read-only. The collector and HTTP role could not open it for reading or writing. The writer could not open the sample database or write the watchdog report or root cgroup membership. |
| Initial admission | Separate probes tried unrelated UIDs with the actual socket group. The kernel identity gate denied both. The authorized UID then submitted an unknown administrative operation, an empty object, an oversized packet and a duplicate key. All six requests were denied. The head remained identical. |
| Initial failure | The fixture stopped the writer in place and waited for health loss. Its PID and the saved head stayed unchanged. The collector produced no substitute journal. The supervisor then forced a writer exit. A different writer PID and fresh collector run appeared. The earlier digest still matched by sequence and the new run advanced the head. |
| Verify | The next boot checked a fresh collector run and earlier hash. The supervisor stopped the monitor, watcher and writer, verified a private clean backup and modified only event one in the disposable journal. Reopening the writer latched the chain break without exposing its endpoint. |
| Locked | A third kernel boot retained lockout with no listener or ready status. The verifier preserved the suspect store, compared the restored bytes against the saved backup, and confirmed that replacing the database alone did not clear the denial. A supervised review step archived the latch and rechecked the chain before service restart. A new run retained the previous anchor. |

The supervisor checked the actual stored start event, writer-derived producer UID, audit chain and absence of control permits at each healthy phase. It passed UIDs and group lists into access probes without inheriting supervisor groups. Poweroff and return used the same two disks. Only the root fixture could inject these faults or archive the latch. This is a simulated operator decision. Independent incident approval and external immutable checkpoints remain outside these results.

The installed transport authenticates roles, not the truth or completeness of telemetry. The writer generates timestamps and digests. A successful append receipt follows commit. Recent reads return a bounded projection. If acknowledgement is lost, a committed tail may exist. The verifier checks continuity and a fresh run rather than promising exactly-once delivery. The installed observer has no actor or lab permit. Older personal and live permit studies use different call paths.

Unprivileged Ubuntu under WSL passed 61 application and 76 offline tests including the serial replay and a four-sample observer check. Windows passed 43 application and 70 offline cases, skipping 18 and six respectively. A portable denial fixture first exposed an eager Linux-only pwd import. It now resolves Unix accounts only when invoking the installed client. Linux exercised the same IPC flow. The architecture check in a temporary copy checked 64 requirements across 20 maps with unchanged diagrams. Earlier counts below refer to earlier source profiles.

Use the command list in [Linux CI](../../.github/workflows/observer.yml), the [Linux build instructions](../../gp1_demo/README.md) and [the installed procedure](../../tools/vmware/README.md#installed-audit-service). The portable import fix after the guest changed the time of Unix account lookup only. [Offline coverage](../../tests/test_se_regressions.py) checks admission failures, one committed sequence, unauthorized peers and a changed prefix with an intact tail. [Replay coverage](../../tools/vmware/test_results.py) checks the exact boot profile. The updated launcher and other guest profiles have account and path adjustments. Their historical numbers below remain tied to the older sources.

## Installed dashboard isolation

The [verifier](../../tools/vmware/installed_dashboard.py) ran under the independent systemd boot probe on an installed Ubuntu 26.10 VMware fixture based on PR 22. Its hardware profile used two virtual CPUs, 3072 MiB, ext4 root on 12 GiB SATA and a separate 512 MiB ext4 state volume. GRUB loaded the installed kernel with no optical media. The only network interface was lo. The privileged fault injector ran solely in this disposable image. [Image preparation](../../tools/vmware/README.md#installed-read-only-dashboard) | [Deployment](../../deploy/README.md)

**Preparation failures.** The first fixture passed the route and access checks but an omitted supervisor helper prevented fault injection. After restoring that helper, a new trial recovered the dashboard but failed during a collector pause. The status health deadline had expired before the outer snapshot deadline, so another API still served its payload. [The corrected reader](../../gp1_demo/projection.py) checks the shorter deadline before selecting any data route. The [regression](../../tests/test_dashboard.py) holds the snapshot clock inside the three-second publication window while expiring its earlier watchdog deadline. It also checks that a read cannot renew validity, and rejects wrong-boot or absent data. Only the final fresh-disk trial supplies the qualification markers.

| Test | Checked result |
|---|---|
| Roles | The probe inspected all three systemd main PIDs for distinct UIDs, empty effective capability masks and NoNewPrivs. An independent subprocess used the dashboard UID and effective group without supplementary groups. It read the snapshot but failed to open it for writing, failed directory write access and could not open either store, collector lock, private export or watchdog report. |
| Control | The role could not signal the other processes, open root cgroup membership for writing or connect to a protected Unix socket fixture. That socket was an inert stand-in. The HTTP service also restricts address families to IPv4. The guest had no lab actor. |
| HTTP | Page, status, history, audit and capabilities returned 200. Three modifying methods per path failed. The approval and control paths returned 404. No caller authentication is implied by a local-only listener. |
| Dashboard exit | Systemd replaced only the dashboard PID. The collector run and both upstream PIDs survived. |
| Collector stall and loss | All four data routes returned 503 after expiry while the UI shell continued to respond. After a forced collector exit, systemd started a different PID and fresh run. Dashboard and watchdog identities stayed fixed. |
| Watchdog loss | The public status showed watchdog_missing. Health returned for the same collector run after the watchdog restarted. The dashboard PID stayed fixed. |

**Return boot.** Both boots passed the same permission and endpoint checks with distinct kernel boot identities and collection runs. The original audit checkpoint matched by sequence and hash after the return boot. Both boots ended with a verified audit, no permit in either role directory and a confirmed private serial poweroff. The [13 public lines](DASHBOARD_ROLE_EVIDENCE.txt) are the allowlisted subset of the two successful serial captures. [Service credentials](../../deploy/aios-dashboard.service) | [Replay](../../tools/vmware/installed_results.py)

On the PR 22 base plus the dashboard changes, non-root WSL passed 58 application cases, 75 offline checks and the four-sample demo. Windows passed 42 application and 69 offline tests with 16 and six platform skips. The architecture rebuild from a private workspace copy checked 64 catalog rows across 20 maps and left the source diagrams untouched. Guest smoke v6 and the earlier study profiles have separate suite expectations.

The setgid runtime directory and private stores restrict ordinary credential access. A trusted collector supplies the projection. The collector still controls the source records and could misrepresent its inputs. The browser cannot establish the identity of a local user from a loopback address. Deployment threat review, accessibility acceptance, and independent audit authority remain open.

**Commands and revision.** From the repository root use `python -B -m unittest discover -s tests -v`, the [offline test list](../../.github/workflows/observer.yml) and `python3 -B -m gp1_demo --samples 4 --interval 0.5` with the existing locked Linux detector. Execute the [installed replay](../../tools/vmware/README.md#installed-read-only-dashboard) with the projection from this change on the PR 22 base. Historical checks below retain their original scope.

## Installed watchdog separation

On Ubuntu 26.10 installed under VMware, two cold boots used the same 12 GiB ext4 system disk and separate 512 MiB ext4 monitor volume. The guest had two vCPUs, 3072 MiB RAM, loopback only and no optical drive. GRUB booted the installed kernel and initramfs. The unit started after the required mount. [Ordered serial evidence](WATCH_EVIDENCE.txt) | [Assertions](../../tools/vmware/installed_watch.py) | [Provisioning](../../tools/vmware/README.md#installed-collector-and-watchdog)

| Check | Observed result |
|---|---|
| Effective identities | Separate live process UIDs on both boots. Both had zero effective capabilities and NoNewPrivileges. |
| File access | A probe with the watchdog credentials could not open either database or the collector lock for writing. The collector credentials could not open the health report for writing. Neither could modify the opposite directory or open the root cgroup membership file for writing. |
| Watchdog stall | The test supervisor paused the watchdog. The dashboard reported watchdog_missing after heartbeat expiry while the collector and watcher PIDs stayed the same. Operation stayed OBSERVE_ONLY. |
| Watchdog exit | After a forced watchdog exit systemd launched a different watchdog PID. The same collector run became healthy again. |
| Collector exit | After a forced main-process exit the surviving watchdog withdrew readiness before service recovery. Systemd launched a new collector PID and run. Only the matching report passed. |
| Return boot | The verifier checked a distinct kernel boot and fresh run against mounted data, looked up the earlier audit hash by sequence and rechecked the full chain. Neither role directory had a permit on either boot. |

The write probes used the service credentials with the configured primary and supplementary groups outside the sandbox. They attempted write opens without changing contents. The dashboard remains a collector-account child. Authority over collector data and the local audit is shared within this trust boundary. The installed checker cannot write a persistent lockout or a control permit. The CLI lab permit path has separate historical coverage.

The application and units ran on the PR 21 baseline with the split profile changes. WSL as an unprivileged user passed 57 application cases, 74 offline checks and four samples. Windows passed 41 application and 68 offline checks with 16 and six skips. Counts below describe earlier checkouts.

## Installed policy and withdrawal

The [installed verifier](../../tools/vmware/installed_policy.py) exercised Ubuntu 26.10 on an isolated VMware installation. The VM booted from GRUB on a 12 GiB ext4 OS disk. A separate 512 MiB ext4 state volume held observer data. It had two virtual CPUs, 3072 MiB of RAM, loopback only and no optical media. The verifier used a separate delegated systemd unit. The observer started independently under its installed account. [Provisioning and replay](../../tools/vmware/README.md#installed-policy-and-revocation)

**Preparation and failed trial.** A workspace capacity failure interrupted initial image preparation. Rebuilding the ext4 image, placing the VM disks on the larger volume and using the installed fixture's known boot code resolved preparation. A preliminary installation reached CPU weight 150 but the supervisor's withdrawal rename crossed a bind mount. Linux returned EXDEV. The failed request left approval present. We retained the failed transcript privately and changed the archive destination to a sibling accessed through the same runtime mount. Only the corrected installation qualifies for replay.

**Caller and file permissions.** The guest had separate locked policy, actor, observer and outsider accounts. The supervisor ran probes with no supplementary groups and a shared transport GID. Each probe attempted to open five files with write access and closed any successful descriptor without changing the value. Only the actor opened the delegated CPU weight. All four roles lacked write access to memory.high, io.weight, the parent cpu.weight and the approval file. Root remains a trusted provisioning role.

The socket test independently exercised one outsider without the group, the same outsider in the group, the actor and a root client. The transport-capable callers received explicit denials with kernel peer-credential audit entries. The policy role failed both the stale request and missing permit checks. Eleven invalid startup cases left no listening socket, pending entry or CPU change. The same admission checks apply after loading a saved file.

**Withdrawal.** The supervisor withdrew approval after the verified 100 to 150 CPU readback. The actor interrupted its active lease, verified restoration to 100 in under two seconds and cleared the pending file. The authorization check runs at startup, before a new write and during the lease. Restoration uses the original target and control identity. The archive cannot serve as approval.

**Third cold boot.** The same installed OS and state disks returned after two clean poweroffs. All three boots had distinct boot IDs, new monitor runs and verified observer state. The archive persisted, the active file remained absent and a fresh PID and start stamp failed enrollment. The supervisor removed the previous stopped actor's socket before the retry. The new attempt left CPU weight at 100, created no socket or pending entry and preserved the private journal byte for byte. [Three-boot excerpt](INSTALLED_POLICY_EVIDENCE.txt) | [Replay checks](../../tools/vmware/test_results.py)

On the installed verification branch based on PR 20, Linux passed 56 application cases, 73 offline checks and a four-sample observer smoke under an unprivileged WSL account. Windows passed 40 and 67 cases with 16 and six platform skips. The isolated architecture rebuild checked 64 requirements across 20 maps. Guest qualification used the same locked actor as the earlier CPU trial. The existing live-media counts below describe that earlier revision.

## Persistent policy and local authorization

The offline VMware trial used Ubuntu 26.10 live media, two vCPUs, 3072 MiB and a separate blank 512 MiB SATA disk per guest. Only loopback was available. The OS overlay was transient. The profile, monitor stores and private actor state persisted on ext4. [Replay markers](POLICY_EVIDENCE.txt) | [Boot and caller assertions](../../tools/vmware/policy.py) | [Reproduction](../../tools/vmware/README.md#persistent-policy-and-local-callers)

Both guest pairs passed and produced identical 13-line public evidence. The first guest used a revised launcher on return to exercise withdrawal during an active lease. The actor binary and saved file format were identical. The second used that revised launcher on both boots. Each had a separate disk and a fresh boot ID on return. The public file contains one copy of the shared sequence.

| Boundary | Observed in the reviewed CPU profile |
|---|---|
| Restart | The first boot observed without a profile, saved the reviewed file and unmounted the volume. The next cold boot checked a changed boot identifier, a new observer run, intact storage and no monitor permit. Enrollment used a new sleep target and start ticks. |
| Invalid configuration | Eleven starts failed before socket creation. Cases covered absence, symlink, empty file, extra fields, duplicate record, wrong UID, wider bounds, different resource, unknown version, writable mode and changed owner. CPU weight stayed at 100 and no pending lease appeared. |
| Caller | A process without the socket group got EACCES. With transport access, an unrelated account, the actor UID and a guest root client each received DENIED. The harness checked a separate peer-credential denial in the private journal for each UID. The filesystem denial occurs before the actor sees a connection. |
| Required health | The enrolled policy UID sent a stale request and then a fresh request before watchdog startup. The journal recorded both denials without starting a lease. |
| Authorized request and withdrawal | The actual collector and watcher established a fresh run. A Unix socket request raised cpu.weight from 100 to 150. The supervisor changed the policy mode to 0666 after verified readback. The actor interrupted the lease, restored 100 in under two seconds, logged an interrupted restoration and cleared pending state. |

The [fixed profile](../../actuator/src/policy.rs) pins one delegated CPU leaf, roles and limits. A privileged guest fixture provides the file and simulates operating roles. Review here means acceptance of that exact fixture by the loader. The installed observer has no automatic actuator entry point. Anyone sharing the policy UID shares its authority. Real role provisioning, authenticated dashboard access, review by the deployment owner and other resources require separate qualification. Requirements 1.6.1, 1.6.2 and 2.2.3 use this lab scope.

WSL Ubuntu passed all 56 application and 72 offline checks as an unprivileged account, plus the four-frame observer smoke. Linux passed four detector and 18 actor tests. Windows passed 40 application and 66 offline checks with 16 and six platform skips. [The replay regression](../../tools/vmware/test_results.py) rejects missing, reordered, duplicated or extra lines. Earlier counts belong to their respective revisions.

## Installed startup

**All four installed boot cases passed.** The monitor started after the state filesystem on three boots. On the boot with the second virtual disk physically disconnected, Ubuntu continued to the independent verifier, without launching the monitor or creating fallback files. [Four-boot excerpt](INSTALLED_BOOT_EVIDENCE.txt) | [Boot assertions](../../tools/vmware/installed.py) | [Installation](../../deploy/README.md)

The guest used the offline Ubuntu 26.10 distribution root, its kernel and native initramfs, GRUB BIOS, two virtual CPUs and 3072 MiB. VMware booted directly from a persistent 12 GiB virtual SATA disk with native ext4 root and a second 512 MiB ext4 disk. The supervisor provisioned the Ubuntu filesystem offline from the release media and installed the account, code, enabled unit, fstab and independent probe on the OS volume once. Each subsequent launch used that same guest and OS installation. The VM had no CD, overlay, network adapter or actuator. Two preparatory bootloader attempts produced an empty console and then a missing partition error. The boot fixture used an embedded serial configuration, a corrected single partition table and filesystem label lookup. Those attempts count as preparation failures and supply no service results.

| Cold boot | Gate | Executed observation |
|---|---|---|
| First | Present state disk | The state mount entered active before the service main process. Zero automatic retries. Both SQLite checks and audit verification passed. |
| Again | Same disks | The new boot and run served a new observation frame, retained the prior chain checkpoint and verified the current export. |
| Missing | State virtual device disabled before powering on | No second SATA disk or mount. The unit was inactive, PID and start timestamp were zero and the OS mount point held no state. The independent probe ran and requested shutdown. |
| Returned | Reconnected original disk | The unit started after the volume on a new boot with zero retries, an intact prior audit prefix and OBSERVE_ONLY status. |

The monitor previously depended on the general local filesystem target. An optional device can fail independently. The installed profile now requires its own mount, orders startup after activation, binds to the mount unit and checks the mount point. The probe is ordered after the monitor job and does not start the monitor. Activation timestamps share one boot's monotonic clock. The probe checks SQLite integrity, previous head continuity, a new run and fresh status on each healthy boot. The missing boot never opened the store. These assertions do not cover a swapped volume with the same label, live unplug, or all packaging and upgrade paths.

## Operator reconciliation

**The Rust lab actuator closed eligible same-boot incidents after explicit review and sealed an uncertain enrollment.** The first [VMware excerpt](OPERATOR_EVIDENCE.txt) covers three separate interrupted CPU leases. A second [extended excerpt](OPERATOR_EXTENDED_EVIDENCE.txt) repeats those cases, adds memory and per-device I/O and rechecks real journal exhaustion. [Guest driver](../../tools/vmware/operators.py) | [Offline receipt logic](../../actuator/src/recovery.rs) | [Review procedure](../../actuator/OPERATOR_REVIEW.md)

These were two additional fresh offline Ubuntu 26.10 VMware live guests with only loopback, delegated cgroup v2 leaves, a separately enrolled sleep task per case, a policy UID and a separate unprivileged Rust actor. The fixture observed verified application and stopped only its enrolled actor. The lab supervisor modeled two reviewer identities by assigning separate Unix UIDs to protected read-only approval files. The identity and access tests exercise the software protocol. Actual team sign-off, independent forensic storage, exclusive delegation in a shared environment and human authentication beyond those OS principals remain external.

| Decision or refusal | Measured behavior |
|---|---|
| Restore | Each profile verified CPU weight 100 to 150 and operator-authorized return to 100. The expanded profile restored memory.high from 134217728 to its captured max and device-specific io.weight from 150 to 100. Each checked final readback, audit completion, exclusive case receipt and removal of pending. |
| Confirm | The supervisor first returned the CPU control to the original value. The actor checked it and closed the incident without issuing a second control write. |
| Retire | Each profile left the control and pending evidence untouched and sealed the enrollment. The isolated guest supervisor alone restored its fixture afterward. This disposition keeps the outcome disputed. |
| Conflicting evidence | An active enrollment, wrong start ticks, missing approvals, a single reviewer, repeated identity, changed proposal, changed live value and replay were rejected. CPU weight stayed at the competing 125 until the supervisor reset the lab scenario and requested a fresh case. The second guest also denied expired grants and approvals attributed to the actor or policy UID. |
| Journal exhaustion | The extended run withdrew all free blocks on a separate actor mount. Before admission the control was unchanged. During a verified lease the actor restored the prior value and retained pending when the completion record failed. Restoring capacity did not permit restart. |

Across two guests there were eight reviewed incidents. Four restored settings, two confirmed an existing prior and two were quarantined. Each case denied replay. The journal tests use the same bounded phase injection as the previous power-loss work. The new hardened actor rejects linked journals even when the link points at the full-device test fixture. The earlier Rust test expected ENOSPC through a link. It now requires ELOOP, while actual capacity exhaustion is exercised in the extended guest. A terminal restoration entry can no longer authorize replay if a later writer sets the same leased number.

Offline Linux regression includes stale boot, changed PID generation, sole membership, matching durable verification, live permit, current-value mismatch, ticket collision, verified history and post-restore readback. The OS component tests ran under Linux. Simulated cgroup files in Rust fixtures provide only component evidence. The separate VMware controls and installed boot runs are the target evidence.

The in-scope guarantee is requirement 1.7.5 for an exclusively delegated lab leaf. A supervisor must substantiate exclusive ownership throughout the incident. Linux offers no atomic compare-and-swap across a cgroup control and a separate owner record. Reboot, ambiguous ownership and legacy pending records rule out a live control write. Retirement retains pending and forbids reuse. The installed unit stays in observation mode. Reviewed persistent policy activation remains outside this test.

### Compatibility and regression after reconciliation

Both VMware operator suites used the real actor and the revised offline entry points. The extended O2 exercise used the tested application binary with symlink-resistant outcome logging, checked the already-restored safeguard and repeated both full-journal points. The [decision markers](OPERATOR_EXTENDED_EVIDENCE.txt) are an allowlist. They omit process IDs, boot identifiers, private enrollment data, requests and approval bytes. Simulation UIDs demonstrate role separation. They do not constitute real human approval.

WSL2 unprivileged discovery passed 56 of 56 application tests and 71 of 71 evidence and review tests. Linux Rust passed four detector and 17 actuator cases. Rust formatting and the four-frame CLI probe passed. Windows passed 40 application and 65 offline checks with 16 and six platform skips. Windows execution does not qualify cgroups or systemd. [Offline verification](../../tools/vmware/installed_results.py) checks the complete four-boot record and both review cohorts. Negative replay removes each phase in turn, reverses order, appends an extra line, repeats markers and mixes profiles. Frozen profiles have separate suite counts.

## Persistent recovery

**One three-boot sequence passed on a single disposable VMware disk.** The observer produced a new run in OBSERVE_ONLY after clean reboot and after sudden virtual power loss. An outstanding actuator incident survived the cut and blocked startup against a fresh target. [Allowlisted markers](PERSISTENCE_EVIDENCE.txt) ط·آ¢ط¢آ· [Profile](../../tools/vmware/persistence.py) ط·آ¢ط¢آ· [Reproduction](../../tools/vmware/README.md#three-boot-recovery-profile)

The P3 launcher used the monitor, collector, watchdog, detector and actuator runtime from the PR 17 merge at `3ffdd7e`. The disposable, offline Ubuntu 26.10 desktop guest used two virtual CPUs, 3072 MiB and a single new 512 MiB ext4 disk. The live image installed the same unprivileged aios unit on each boot. Monitor state, private actuator evidence and a private checkpoint survived on that disk. The supervised tests used a separate, exclusively delegated CPU leaf containing one sleeping target. The normal service had no actuator connection.

| Stage | Observed result |
|---|---|
| First boot, admission with zero blocks | A 4 MiB actor-only tmpfs reached zero free blocks before the request. The actor returned a capacity error and exited. CPU weight remained 100. Creating the pending entry succeeded but no payload fit. Treat even an empty entry as unresolved. |
| First boot, capacity failure during a lease | A different actor verified 150 from a prior 100. The fixture aligned the next log append and consumed all remaining blocks. The readback returned to 100. The actor exited with ENOSPC and no durable restoration row. Pending bytes survived and restart remained denied after the fixture released capacity. |
| Clean reboot | An orderly stop preceded the checkpoint and explicit unmount. VMware ejected the live desktop ISO during reboot. The same ISO was reconnected after transient live-media read errors. Recovery used the same scratch disk, a different kernel boot ID, a fresh dashboard and export run, the saved audit prefix and an unchanged committed sample. |
| Hard cut on the second boot | The fixture observed a CPU lease at 150 with a synced verification record and pending file. It froze the actor to hold the cut window and dirtied a 256 KiB sample in a separate uncommitted SQLite transaction. It checked a nonempty rollback journal header, a live monitor and the leased weight. The host confirmed VMware hard power-off of that named VM during the armed window. |
| Third boot | The kernel reported ext4 recovery. The sample rollback journal was present before service start. Both databases passed integrity checks after reopening. The saved committed sample matched exactly, the earlier audit head was present in the verified chain and the fresh observer reported the new boot. The pending entry and verified lease log survived. A new actuator refused enrollment, preserved pending byte-for-byte and left the newly created CPU leaf at its own prior value. The guest requested poweroff and VMware reported zero running guests. |

The first attempted launch P1 stopped at a duplicate fixture path before journal injection. P2 reached the first denial and then timed out because the existing partially allocated log page still accepted an append. P3 separates policy and journal directories and ends the verified test log on a page boundary before filling the private mount. It asserts both the write failure and kernel readback. Only P3 completed the sequence. The power cut destroys the original in-memory cgroup. A new boot cannot attest to a rollback on the old group.

### Validation boundaries

This checks process and guest recovery against a VMware virtual disk. The physical host, storage controller caches and other guests stayed outside the fault target. The supervisor explicitly started the unit from a live overlay after mounting durable state. Production installation, unattended operating-system boot ordering, repeated cuts at every write boundary and replacement of an entire audit store need separate validation. Pending evidence continues to require operator review.

Linux regression after the guest run passed 56 application tests, 70 offline tests, 15 Rust actuator tests and four detector tests. The unprivileged observer emitted four frames. Windows passed 40 application and 64 offline cases with 16 and six platform exclusions. The three-boot profile runs the incident checks alone. The suite totals here refer to separate Linux and Windows runs.

The independent Linux test redirected the completion log to a full device after verification. It confirmed ENOSPC, restoration, retained evidence and denial after log availability returned. The startup fixture also exercises an empty pending entry. The [replay test](../../tools/vmware/test_results.py) checks the published sequence and negative records. The cut marker is a host observation paired with guest evidence. No serial dumps, guest identifiers or proposal values are required to replay the marker order.

## Lifecycle

Base PR 16 with runtime and profile changes in `05e2862`. Ubuntu 26.10 live media, two vCPUs, 3072 MiB RAM, fresh 512 MiB disposable disk per boot, VMware, loopback only. The launcher used the cached kernel, initrd, detector, actor and Rust fixtures from the earlier pinned build. The binaries' source files did not change. The live overlay installed the [service](../../deploy/aios-monitor.service) as the unprivileged aios user with private state, an empty capability set and NoNewPrivileges. Login, process and lease identifiers and full transcripts stay private.

**Initial trial A1 failed.** Restart and SIGKILL recovery worked. Storage exhaustion produced a second SQLite error when the collector attempted to log failure to a full store. In a separate CPU leaf, collector SIGKILL left the last frame eligible until the ordinary two-second expiry. The actuator read the prior value back at normal expiry and incorrectly recorded successful completion. The injected interruption therefore failed the recovery criterion and the suite halted. No later cases from that boot are credited.

**Corrections.** The observer recognizes SQLite full, ENOSPC and quota exhaustion. It exits 75 with a capacity diagnostic outside the failed store and preserves the primary exception if the failure state cannot be written. Systemd bounds repeated starts. The watchdog now checks that the collector holds its exclusive lock for the sampled run before every permit renewal. The regression releases that lock while the last frame is still fresh. The permit disappears and the watchdog reports a missing collector.

| Fault | Required observation and result in the corrected guest |
|---|---|
| Orderly restart | The prior run had a stop event. A new run, matching export and live read-only status reported OBSERVE_ONLY. |
| Kill monitor main process | Systemd recorded one automatic restart. The new run passed both SQLite integrity checks and audit verification. |
| Full state store | The 32 MiB service mount reached zero available blocks. Both the writer and its retry failed with 75. No ready response survived the failed retry. Releasing the fixture file allowed automatic restart, a fresh export and the prior audit head still present in the verified history. |
| Kill collector under lease | The independent watchdog removed permission. The actuator marked the trial incomplete, restored cpu.weight from 150 to 100 before two seconds and cleared pending. |
| Kill actuator under lease | The CPU weight stayed at 150. Reopening was denied and pending was byte-identical. The guest fixture verified the captured 100 after a supervised write to its exclusively owned leaf. |
| Full policy store under lease | A separate 8 MiB mount reached zero available blocks. The collector exited 75 and the watchdog withdrew the permit. The surviving actuator restored and read back 100 before two seconds, then cleared pending. |

**B1** ran the service on a private 32 MiB tmpfs. The [sanitized transcript](LIFECYCLE_EVIDENCE.txt) includes six normal and audit-mutation trials across CPU, memory and I/O. The three additional lease faults used a separate CPU leaf per case. Unprivileged application tests passed 56/56 and Rust 14/14. Replay validates the six numeric readback rows and requires ordered success markers for the additional incidents. [Reproduction](../../tools/vmware/README.md#lifecycle-and-storage-faults)

**B2** repeated the full profile on a fresh guest with [32 MiB loop-mounted ext4 evidence](LIFECYCLE_EXT4_EVIDENCE.txt). The backing file lived in the live guest. The fixture stopped the monitor and started an unprivileged SQLite writer on its existing audit database. The writer began an immediate transaction, dirtied the first event with a 256 KiB replacement and killed itself before commit. The nonempty rollback journal had a nonzero header. Starting the installed service removed the hot journal through SQLite recovery. The chain verified and both stores passed integrity checks. All six ordinary and injected readbacks and all three lease incidents passed again, followed by 56/56 Python and 14/14 Rust checks. The installed monitor stayed in OBSERVE_ONLY on both boots. The live environment reported busy loop devices on forced shutdown after suite completion. All recovery checks preceded shutdown. The lease cases used separate lab processes.

The WSL2 unprivileged account passed 56/56 application and 69/69 offline checks. Windows passed 40 application and 63 offline checks, with 16 and 6 platform skips. A process restart preserves the running kernel and filesystem. Neither a physical power cut nor a reboot with an outstanding lease was exercised. The actuator journal and supervisor output remained writable during storage faults. A private loopback dashboard can disappear during a crash. Use the external service manager for failure details while the endpoint is offline. [Operator procedure](SOFTWARE_ENGINEERING_RUNBOOK.md#service-incident-triage)

## Earlier executed matrix

Counts within a cell are pass / fail / skip. A rerun is a repeated observation of the same tests.

| Scope | Windows Python 3.12 | WSL2 Ubuntu 26.04.1 | VMware Ubuntu 26.10 |
|---|---|---|---|
| Application discovery | 40 / 0 / 15 | 55 / 0 / 0 | 55 / 0 / 0 in second control image |
| Offline replay and defense | 62 / 0 / 6 | 68 / 0 / 0 | Outside the guest package |
| Detector unit tests | Linux-only | 4 / 0 / 0 | Static binary exercised from Python |
| Actuator fixtures | Linux-only | 14 / 0 / 0 | 14 / 0 / 0 in both smoke guests |
| PR 15 confirmation | Original scorer and redacted replay | Aggregate replay | Each of B, R and T passed 41 Python and nine actuator tests |
| Safety R1 | [Offline result parser](../../tools/vmware/results.py) | Built test and release Rust | 54 / 0 / 0. All six readback and rollback checks passed. |
| Safety R2 | [Control rows](CLOSEOUT_CONTROLS.json) | Updated collector and tests | 55 / 0 / 0. All six controls returned to their initial values. |

Windows skipped Linux process, socket, identity and native detector checks. CI and WSL ran the Linux checks. The initial WSL application discovery ran under root. Two child launches were rejected by the unprivileged-account requirement. The corrected Linux invocation used nobody, a build in the isolated Linux tree and detector installation before discovery. Both detector release and locked actuator builds, locked tests and Rust formatting passed. Artifacts were built with Rust 1.101 and linked statically against musl for the guest. The WSL observer probe uses four frames at 0.5 s. Both 16 s defense commands checked finite output, stale evidence and absence of a permit.

The guest at PR 15 was frozen before other edits. The revised safety profile had two smoke launches. Both used clean scratch media, 2 vCPUs, 3072 MiB and no network. No RAM score is assigned to either. In R1, deliberate audit mutation triggered the safety stop and printed a Python traceback on collector exit. R2 emitted a controlled error and returned failure without the traceback. All 12 controls restored the baseline and cleared the durable marker. The audit fault remained injected throughout the affected trial. A Python 3.14 ResourceWarning in both guests came from an unclosed SQLite connection in the observer test. The fixture now explicitly closes it. The final WSL test suite covers that cleanup. [Control replay and release caveats](VM_VALIDATION.md)

## How to repeat

The [Linux job](../../.github/workflows/observer.yml) pins the inventory of modules and detector-install order. From a clean checkout with Linux Python 3.11+, x86-64 Rust and a C linker, run these commands under a regular user. Keep the locked actuator dependency cached for disconnected use.

```bash
cargo test --locked --offline
cargo build --release --locked --offline
install -m 755 target/release/deadlock gp1_demo/deadlock
python3 -B -m unittest discover -s tests -v
python3 -B -m unittest tools.vmware.test_results tools.vmware.test_study tools.vmware.test_matched tools.vmware.test_ram_window tools.vmware.test_deadlines tools.vmware.test_tail tools.vmware.test_startup tools.test_defense_review
cargo test --locked --manifest-path actuator/Cargo.toml
cargo build --release --locked --manifest-path actuator/Cargo.toml
cargo fmt --all --check
cargo fmt --manifest-path actuator/Cargo.toml --check
python3 -B -m gp1_demo --samples 4 --interval 0.5
python3 -B -m gp1_demo.defense --seconds 16 --cycle
python3 -B -m gp1_demo.defense --seconds 16
```

## Independent checks

* [Runtime integration](../../tests/test_runtime.py) covers live collection, retention, identity, socket-free observation, read-only routing, freshness and genuine cooperating waits. [Handoff fixtures](../../tests/test_inference.py) exercise missing files, per-resource units, counter reset and identity reuse, cutoff, model mismatch, abstention and strictly timed mock replies.
* [Faults](../../tests/test_recovery.py) cover a storage cap rollback, committed reads during a writer transaction, missing or future stores, broken audit after repair, process-generation gaps, expired evidence, detector silence, malformed paths, and denial for memory, CPU and I/O. [Additional permit and authorization checks](../../tests/test_se_regressions.py) exercise time passing during audit and withdrawal after collection stops.
* [Actuator fixtures](../../actuator/src/tests.rs) use private regular files and socket pairs. The tests exercise peer and PID identity, startup journal collisions, external writer behavior, ownership, journal exhaustion, control aliasing and revoked permits. [Mutex graph cases](../../gp1_demo/deadlock.rs) include a finite 8,000-edge chain and a terminal two-thread cycle, a self-cycle, two independent cycles, a tail and malformed records.
* [HTTP fixtures](../../tests/test_dashboard.py) exercise dashboard and status, history, audit and capabilities. An unknown route gives 404. Incorrect Host and cross-site requests give 403. POST, PUT, DELETE, PATCH, TRACE, OPTIONS and HEAD have no implementation and return 501. DB snapshots before and after agree. The frontend receives no control API.
* [Browser automation](../../tools/check_dashboard_recovery.py) passed on Chrome 159.0.8154.113 using Playwright with a local HTTP fixture. It checks identity, stale sample and snapshot timing, quality, controls, tabs, HTTP 503, session history, recovery and narrow widths. Separate Linux integration verifies the real API.
* [Boot replay](../../tools/vmware/test_startup.py) verifies source markers, ordered releases, strict throughput gates and historical archives, recomputes every synthetic row and exercises malformed orders. The observed T miss count and restoration evidence are preserved in [the result](RAM_STARTUP_FINAL_RESULTS.md).

GP1 acceptance is limited to the isolated fixtures, unprivileged observer and delegated groups actually covered. Browser assistive-device testing, capacity limits under sustained load, installed service supervision, multi-user approval, SIGKILL while holding a live control and power-loss recovery are outside this executed set.


## Measured verification boundaries

The injection in the safety suite edits only a temporary audit row in a disposable VM. The six trials per boot combine CPU, memory and I/O with normal lease expiry and loss of approval due to that modification. They are distinct from the three trial workload boots. The first smoke transcript has three audit-fault collector exits with Python exceptions. The second consumed the same faults with structured collector shutdown. A serial permission error would invalidate the launch. No other safety results were substituted.

The final WSL check ran on Python 3.14.4 under a separate Linux directory. Cargo was 1.101.0 with the x86_64-unknown-linux-musl target. Windows Python 3.12.10 reported 15 application skips and six replay skips. Linux reran both groups with zero skips. No forecast fixtures use a real provider. The first unsuccessful root-only run is recorded above. Windows and WSL counts overlap across checks.

### Rebuild and test from a clean dependency cache

To prefill support crates during approved setup use `cargo fetch --locked --manifest-path actuator/Cargo.toml`. No extra Python packages are needed by application discovery. Install Playwright and Chrome only for the separate browser command. Enable the browser fixture with `python -B tools/check_dashboard_recovery.py --browser /path/to/chrome`. For CI use the linked workflow's inventory. The Ubuntu 24.04 hosting runner is a compatibility check. Target kernel trials are recorded separately.

For the three-arm offline score see [startup results](RAM_STARTUP_FINAL_RESULTS.md). Each block includes three scored arms. The forced recovery arm at the end of each boot has a separate fault deadline.


[Closeout implementation](https://github.com/Ammar-M-Eid/AIOS/commit/1613d5c961d01041a23c29e3c48ba6b77dbc79f5) | [PR 16](https://github.com/Ammar-M-Eid/AIOS/pull/16) | [Launch revision](https://github.com/Ammar-M-Eid/AIOS/commit/f28dadd062db6af69454a7c9e4f5d25d8e96100c)


The [first branch action](https://github.com/Ammar-M-Eid/AIOS/actions/runs/52402202332) completed successfully. An isolated offline replay requires all three scored openings. Two control-only launchers have separate test inventories. The revised workflow checks cargo fmt in each crate.
