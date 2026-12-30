# Rust lab actuator

## Offline operator reconciliation

Review the [two-person recovery procedure](OPERATOR_REVIEW.md) before restarting a stopped lab enrollment. A normal launch never consumes pending or admits a new target in a retired directory. Review and reconciliation are separate local commands. Lab changes require both approvals, exclusive delegation, a matching boot and complete verification records. The standard observer has no recovery route.

## Current coverage at closeout

For current code use the [build report](../documentation/gp1-final/SOFTWARE_ENGINEERING_TEST_REPORT.md), [requirements verification](../documentation/gp1-final/SOFTWARE_ENGINEERING_COMPLETION_MATRIX.csv) and [operator procedure](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md). The [paced cohort](../documentation/gp1-final/RAM_STARTUP_FINAL_RESULTS.md) missed 12 of 810 deadlines. The split series retains 25 of 810 as its historical result. The earlier sections below remain tied to their respective revisions.


**RAM result under verified guest kernel reservation.** With guest CPU 1 reserved, median paired p95 fell 96.69% over all 90 responses. The competing worker retained at least 80% of its reference jobs in 9/9 pairs. Its worst result was 81.34%. The experiment passed the predeclared lab test. This condition enrolls the competing worker on a dedicated guest vCPU. Normal operation remains read-only.

[Full study](../research/RAM_RESERVED_RESULTS.md) · [All job counts](../research/ram-window/reserved/summary.json) · [Two-page review](../research/ram-window/reserved/RAM-window.pdf)

**Earlier scheduler studies.** With separate guest CPUs, full-window p95 fell in 9/9 pairs. The median paired reduction was 95.56%. The competing worker kept at least 80% of its reference job count in 8/9 pairs. Its lowest ratio was 77.97%. This profile failed the screen. Default scheduling reduced median paired p95 by 94.04% and retained at least 80% of peer work in 8/9 pairs. Its weakest pair retained 65.30%. Service operation stays read-only.

[Two-page RAM comparison](../research/ram-window/peer/RAM-window.pdf) · [All nine guest CPU pairs](../research/RAM_PEER_RESULTS.md) · [Default scheduler](../research/RAM_WINDOW_RESULTS.md) · [Audit response](../documentation/gp1-final/REVIEW_RESPONSE.md)

[Ubuntu 26.10 contention study](../research/WORKLOAD_RESULTS.md) covers real CPU hashing, memory reclaim and direct I/O. Six unloaded and three loaded recovery checks passed. The policy gate stayed closed in all nine D trials.

Ubuntu 26.10 is the project target. In an isolated VMware guest the Rust actuator changed and restored cpu.weight, memory.high and per-device io.weight. All six trials passed, including one watchdog fault per resource. The normal service stays read-only. AI integration is deferred. See [test conditions](../documentation/gp1-final/VM_VALIDATION.md).

A Linux-only experimental adapter for an already delegated cgroup v2 leaf. It is absent from default startup, the research harness and the monitoring service. Tests use temporary files and socket pairs. No host limits should be changed until delegation, authority, bounds, idle behavior and recovery are independently reviewed in a disposable VM.

## Contract

Build and test with a current stable Rust toolchain and Linux linker.

    cargo test --locked --manifest-path actuator/Cargo.toml
    cargo build --release --locked --manifest-path actuator/Cargo.toml

### Persistent enrollment in the offline guest

The [two-boot fixture](../tools/vmware/policy.py) runs `aios-actuator --reviewed-lab PID START_TICKS` under the dedicated actor account. Provision the protected ext4 directory at /run/aios-persistent before launch. The supervisor owns the directory and its single-link regular policy file, mode 0644. [The exact v1 line](src/policy.rs) ends in one LF. Unknown fields, links, additional records, other roles and wider limits fail admission.

Only the reviewed CPU leaf in the smoke unit is eligible. The supervisor creates a new single-process enrollment every boot. Policy UID 61001 shares group 61003 with actor UID 61002. The policy and its watcher share an identity and a private state directory. The socket group only provides transport access. The actuator checks the connecting UID and verifies request freshness, scope, process generation and a current same-run permit. It rechecks the profile before writing and at each lease health check. Withdraw approval by removing the file, then check prior readback and the journal. Escalate an unresolved record through [operator review](OPERATOR_REVIEW.md).

The supervisor controls the mount, launch command, delegated file and accounts. Provision only the reviewed command for this profile. A compromised authorized account, a privileged supervisor replacing the actor or an unrelated writer with control access exceeds this trust model. The installed observer has no enrollment launcher.

### Direct experimental enrollment

The explicit lab argument order is:

    aios-actuator --lab PRIVATE_DIR PERMIT POLICY_UID GROUP PID START_TICKS RESOURCE MIN MAX DEVICE

- PRIVATE_DIR is a dedicated, persistent actuator-owned directory, mode 0750. The socket is actuator.sock, mode 0660. Use a dedicated shared group for the policy process. A pending journal prevents restart. Review the prior session and any outstanding record before a restart. The current launcher takes an exclusive directory lock. A leftover socket must belong to that account, have one link and reject a connection before the actor compares the inode and removes it. Active listeners, symbolic links, ordinary files and unresolved state block launch.
- PERMIT is the watchdog file. Start the standalone python3 -m gp1_demo.service watch command with --permit-dir pointing to a private, group-readable watchdog-owned directory. The permit file is named permit and is mode 0640. Use a dedicated group or setgid directory to grant the actuator read access. Keep the SQLite state directory private.
- POLICY_UID is a distinct, non-root UID authenticated with SO_PEERCRED. The python3 -m gp1_demo.service collect command requires --actuator SOCKET, one --pid and --proposal FILE to opt into the lab protocol. A standalone watch must use the same state directory. Leave the collector disconnected from untrusted proposals.
- GROUP is an existing canonical path beneath /sys/fs/cgroup with a leaf starting aios-lab-. PID must be the sole member. START_TICKS comes from proc stat field 22. No process movement, group creation or permission changes are performed.
- RESOURCE is cpu for cpu.weight, memory for memory.high or io for io.weight. Only a single resource is accepted per instance. MIN and MAX are reviewed bounds in weight units or bytes. Memory values must be page aligned. DEVICE must be a major:minor with an explicit existing weight for io, otherwise a dash. io.max and memory.max are excluded.
- The process refuses root and requires ownership of the selected control file. Many standard systemd layouts do not grant this ownership. Treat unsupported delegation as unavailable. Do not grant broad privileges to work around it.

## Lifecycle

Each connection carries a bounded text request with six fields: run ID, monotonic evidence timestamp in ns, PID, start ticks, resource and integer value. A fresh permit must match the run. The actuator checks identity, a ten-second cooldown, bounds, membership and control availability. It records the prior value before writing and replies VERIFIED only after matching readback. That reply confirms the temporary lease, not later recovery.

The two-second lease ends early on lost health or identity. Restore requires the same group inode, process identity, sole membership, device identity where applicable and unchanged leased value. The local leases.log records outcomes. A changed target or inconclusive restore leaves pending and stops the service. SIGINT, SIGTERM and SIGHUP are deferred during a lease. Power failure or SIGKILL can still leave an outstanding change. No automatic crash recovery is claimed.

## Limits

Preconfigure exclusive ownership of a test group with no competing writers. procfs and cgroupfs do not provide a single transaction across identity checks and control writes. This code cannot guarantee atomicity against external process movement or reconfiguration. The permit, socket and journal must be in trusted locations. Python and Rust audit records are separate. The actuator has no network, model, shell or process-termination interface.

## Isolated memory window

The [new fixture](../research/RAM_WINDOW_PLAN.md) uses the dedicated startup flag `--lab-ram-window` in place of `--lab`. Only the trusted guest launcher selects this mode. A request cannot select its lease length. The Rust process requires a memory target, bounds of 67108864 and 167772160 bytes, the original value 67108864 and the requested value 167772160. Other combinations fail before the first control write. The foreground workload stays in its existing group.

The six-second timer spans a 4.5 second scheduled burst. Identity, setting and health checks still run every 100 ms. Health loss triggers guarded early restoration. The ordinary lab keeps two seconds and the existing cooldown applies to both profiles. A permit or journal failure requires the same review as the original protocol. The six seconds are a timer budget. Scheduling and synchronous restoration can extend the observed time. Use observation for ordinary service.

## Local restart test

The socket recovery fixture in src/tests.rs binds a real Unix stream socket in a throwaway state directory. It asserts that a locked enrollment, listening socket, pending record, symlink and foreign file cannot be replaced. The owner can rebind a stopped socket when the journal is clean. This start-path change follows the original eight-test guest payload. Replay the prior transcripts using the documented frozen revisions. Keep ownership exclusive. The check cannot synchronize with an uncooperative process using the same UID.
