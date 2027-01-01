# GP1 operator runbook

## Privileged action review

For a denial, preserve the writer-assigned incident ID, the kernel peer attribution and the gate result. For a live or interrupted lease, follow [the evidence lookup](../../deploy/README.md#correlated-action-evidence). Verify the three records that identify policy intent, actuator readback and restoration before releasing a held target. The dashboard is read-only. A lease acknowledgment can predate restoration. The [installed action evidence](ACTION_TRACE_EVIDENCE.txt) contains the public pass conditions.

Run on Linux as an ordinary user. The observer is the default. All measured cgroup changes require an authorized, isolated and disposable target.

## Trace an incident and review a denied checkpoint

Use the incident ID in /api/status to select matching details.incident_id records from /api/audit. Sort by audit_seq and compare the run, producer UID, reason and source_ns with the saved monotonic sample. Detection, denial and fallback share the first sample. Recovered points at new evidence. The view contains the latest 30 entries. For older events, use an offline verified copy of the full journal. A new run or missing cycle evidence cannot close a prior cycle. Preserve incomplete traces after a crash.

If the installed writer has no socket, inspect its service result, journal and witness availability. Reconnect the same host stream and check the exact head before restarting. On a latched conflict, isolate the guest, preserve both histories and obtain a reviewed matching backup. See [witness setup and recovery](../../deploy/README.md#external-checkpoints-for-the-installed-observer) and [observed results](SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-incident-and-checkpoint).

## Installed boot and pending lease response

For the persistent systemd profile follow the [mount guide](../../deploy/README.md). A missing dashboard together with a failed state mount means the observer is unavailable. Inspect both units, the backing device and the prior checkpoint before accepting a new run. The underlying OS directory must stay empty.

For the installed [writer service](../../deploy/README.md#installed-audit-boundary) inspect the dedicated journal and submission directory before trusting the observer. If receipts stop, check the writer PID, the data mount, journal free space, receipt path and collector run. Preserve the last verified hash. A missing receipt does not prove that the append rolled back. A review latch must survive a normal restart. Use the [offline recovery procedure](../../deploy/README.md#recovery) under authorized supervision before reopening. Keep all controls disconnected.

For the earlier [installed three-account observer](../../deploy/README.md), check aios-dashboard.service independently. The page can return 200 with stale data routes returning 503. Inspect the publisher and watchdog before restarting HTTP. Check tmpfiles ownership on /run/aios-view and group-read mode on view.json, then compare the boot and run with the active observer. Restore the failed unit and require fresh OBSERVE_ONLY data before continuing. Do not grant the HTTP account database access to correct a failed view. Stop all three units before migrating existing stores.

For the earlier [two-account observer](../../deploy/README.md), inspect both service PIDs and restart counts. If the dashboard reports watchdog_missing, check the health file owner, current boot and run and group access to both stores. Restore the failed unit independently and wait for a fresh matching report. If verification fails preserve the database pair, stop both services and review the audit before restarting. An earlier private 0700 store needs the offline migration in the deployment guide.

For the [installed enrollment test](../../tools/vmware/README.md#installed-policy-and-revocation), check both filesystems and the protected authority directory. Withdraw approval by renaming the policy to the unused archive name within the runtime binding. A rename to the backing path can fail with EXDEV even when both names resolve to the same disk. Treat a failed rename as continuing authorization. Check that admission is closed, verify the original CPU weight, and preserve the outcome and any pending record for review. Start a new fixture after an interrupted test.

For a persistent CPU trial use [the two-boot fixture](../../tools/vmware/README.md#persistent-policy-and-local-callers) and [the dedicated actor roles](../../actuator/README.md#persistent-enrollment-in-the-offline-guest). Check the volume, profile bytes, protection, socket group and role ownership before provisioning the actor. Re-enroll the new process with fresh start ticks. Keep the reviewed command fixed. On refusal leave the monitor observing, inspect the private denial record and recheck the watchdog run. A missing or unsafe file requires supervisor review. A pending journal also requires operator review.

For the delegated laboratory profile use the [offline two-person procedure](../../actuator/OPERATOR_REVIEW.md) and the [recovery ledger](FAILURE_AND_RECOVERY_MATRIX.csv). The operator may propose a guarded same-boot restore, a no-write confirmation or permanent quarantine. A missing record, uncertainty, device replacement or a new boot does not authorize a control replay. Preserve all incident state and keep admission closed on any failed or ambiguous step.

## Prerequisites and launch

Use the [locked Linux build and tests](SOFTWARE_ENGINEERING_TEST_REPORT.md#how-to-repeat). Check the detector before starting the dashboard. Keep the state outside the checkout, on a private Linux filesystem. The following example uses no proposal file or actuator.

```bash
umask 077
work=$(mktemp -d)
python3 -B -m gp1_demo.service doctor
python3 -B -m gp1_demo.service run --home "$work/state" --pid "$$" --count 60
python3 -B -m gp1_demo.service verify --home "$work/state"
```

Open http://127.0.0.1:8765 while collection runs. Expect warm-up on the first frame. Check the current session, PSI scope, process start ticks, collector, heartbeat, quality, lock scope and audit. Host CPU full is undefined. Unknown disk and process rates require a second valid sample. Empty pressure means unavailable unless a numeric zero was measured. On a failed read, check service ownership, free storage and freshness before diagnosing the workload. Wait for a new frame and new heartbeat. Reconnected viewers must show the live run. Keep the interface on loopback.

For the tracked mutex demonstration follow the [enrollment example](../../gp1_demo/README.md). Use a fresh, private snapshot directory and a single trusted registry. The demo launcher verifies stale evidence and a finite dashboard session.

```bash
python3 -B -m gp1_demo.defense --seconds 16 --cycle
python3 -B -m gp1_demo.defense --seconds 16
```

Run the [browser fixture](../../tools/check_dashboard_recovery.py) in a Playwright development environment with the approved Chrome executable. The test opens fixtures on loopback. It does not require the live state.

## Failure handling

First stop accepting new lab requests. Preserve the actuator journal, readback, watchdog evidence and original private state. For pressure alone use the built-in observer and look at the actual bottleneck. A detected cycle is scoped to the enrolled mutexes. Normal contention, resource saturation and starvation can all occur without a cycle. A stale, incomplete, unsupported, failed or timed-out snapshot yields unknown.

### Audit and paired databases

Stop the service normally before taking a coherent backup. Copy the entire private directory as a pair using an operator-approved protected medium, including any rollback journals and the audit.lockout marker. Retain the boot and run identity and check audit continuity with an external trusted checkpoint where available. Verify a separate copy before use. The CLI checks the local audit. The local socket is optional and restricted to the isolated profile. Check SQLite integrity for both stores with read-only tooling. If a database is absent, the head mismatches, user_version exceeds one, or the disk is full, keep the service inactive and check the [failure table](FAILURE_AND_RECOVERY_MATRIX.csv). The observer can demonstrate with a separate blank directory after preserving evidence.

The sample store defaults to 600 frames and a 128 MiB page budget. The audit store keeps all events up to 128 MiB. Both use synchronous FULL in writer connections. Budget scratch space for rollback journals. A zero-version GP1 database retains its existing rows when opened by the matching schema. Do not lower future schema versions. Use service verify on the original directory and record the result. Never discard an audit directory, recreate a missing store or erase a lockout to get a green check. Recovery from latched damage requires a reviewed backup, independent reconciliation of external leases and a new clean observation session. Archive access and retention require the owner's decision.

### Pending lease, actuator death and restart

1. Close admission and wait for the live lease owner to exit its normal recovery path. Do not run two lease actors. A failed client reply leaves the outcome unconfirmed until the lease journal is read.
2. Record the private pending entry, leases.log and permit state. Compare group inode, resource and unit, device, PID and start ticks, leaf membership, UID tuple and verified before/leased values against independent readback. Inspect journal permissions and the unique actor socket. An orphan socket alone does not prove a safe restart.
3. A replaced process, device, owner, competing writer, already-restored value or reboot requires fresh evidence. Compare the signed incident disposition with the actual pending marker and enrolled target. Use the offline two-UID review procedure above. Never apply a recorded value on the strength of a numeric match alone. With an uncertain write or lost audit, preserve pending and require a second authorized reviewer. Retire an uncertain guest after preserving the evidence.
4. The operator must confirm original settings and the absence of a conflicting owner before closing the incident externally. Use a new lab directory and enrollment after review. The service stays in observer mode throughout. The launcher can run only in a disposable lab guest with a delegated scratch group.

### Laboratory and reproduction

Use the [guest procedure](../../tools/vmware/README.md). Verify the profile, offline adapters, new scratch disk, published ISO hash and fresh transcript before startup. Do not reuse the original guests. For a safe offline RAM replay follow the [scoring commands](RAM_STARTUP_FINAL_RESULTS.md). Recovery proof requires observed readback, restored prior, verified write, cleared journal and complete serial markers. Preserve any conflicting, failed or incomplete result separately. A host-wide service cannot acquire a guest delegation implicitly.

## Private data and handoff

The collector stores numeric process, boot and cgroup evidence. Never publish the state directory, exports, model transmissions, identifiers or raw serial stream. Export only into a private reviewed directory and authorize each intended process in advance. The GP1 default records neither process names nor arguments. The [AI contract](AI_INTEGRATION_CONTRACT.md) is an isolated handoff. No course forms, credentials, datasets or checkpoints are required to execute a local demonstration.


### Lifecycle rehearsal

Use `python3 -B -m gp1_demo.service run --home "$work/live" --port 8765 --count 15` for a finite read-only session and `python3 -B -m gp1_demo.service verify --home "$work/live"` after shutdown. Ordinary terminals should not point to a permit folder. The watchdog and web component share a supervision parent in this mode. If a companion dies, the collector reports failure. The deployment example binds to an unprivileged service account with a local directory created by systemd. Observe the [service unit](../../deploy/aios-monitor.service) and the [conditions](../../gp1_demo/README.md) before considering installation. The collector writes one UTC timestamp per sample. Audit verification uses a different file and sequential order.

### Reboot and actuator journal triage

1. Leave the controller offline and close admissions. Keep the previous private enrollment, pending file, lease log, control readback, local audit and supervisor records. Include an empty pending file. A failed allocation can leave a directory entry without any recoverable owner fields.
2. Check available blocks, inodes and quota in the actor directory separately from the observer and policy stores. Preserve the original directory for review. Restoring capacity alone provides no authority to resume a pending lease. An absent final record can accompany a verified restoration.
3. Compare the current boot and run to the last trusted checkpoint. Verify both SQLite stores after ordinary SQLite rollback and verify the audit prefix. Keep the dashboard unavailable until the observer reports a fresh run and current evidence. Treat an unmatched start as an interrupted session.
4. Reconcile any outstanding action with the operator and a second reviewer. A recreated leaf, a new boot or a different identity invalidates the old enrollment. A matching numeric value cannot identify its writer. Preserve disputed evidence and keep control disabled. Review a new enrollment separately after reconciliation.

### Service incident triage

On a provisioned guest, inspect the observer from a separate terminal. The dashboard can disappear with its parent. Run these read-only checks while systemd supervises the installed unit.

```bash
systemctl show aios-monitor.service -p ActiveState -p SubState -p Result -p ExecMainStatus -p NRestarts
journalctl -u aios-monitor.service -n 60 --no-pager
df -h /var/lib/aios
df -i /var/lib/aios
```

Expect a fresh run identifier, OBSERVE_ONLY mode, a current heartbeat and a matching features export after recovery. A killed process can leave an unmatched start event. Never manufacture a stop event to balance it. A prior export alone cannot establish readiness.

Exit 75 with AIOS_STORAGE_FULL indicates a capacity or quota failure, including the configured SQLite page ceiling. Stop the affected unit before investigating a sustained fault. Preserve both stores, sidecars and any lockout or pending record. Recover space outside the evidence set and follow the backup and verification instructions above. After review, the authorized guest operator can use `systemctl reset-failed aios-monitor.service` and `systemctl start aios-monitor.service`. Systemd retries after five seconds and caps starts at eight per minute. A failed audit or unmatched lease still requires the incident procedure. Never delete an audit row, marker or pending file to restart.

The separate lab watchdog checks the run identifier under the collector's exclusive lock before renewing a permit. Process death releases the lock. Allow for polling and readback. If the actuator dies after applying a value, the kernel setting may persist. Freeze new proposals and use the exclusive-owner recovery procedure above.

### Command diagnostics

If verification fails, look for the state marker first and retain a copy. Verify the original actor readback before any controller action. On local startup, check whether the permit is absent, whether the dashboard address is available, whether both stores have user_version 0 or 1 and whether the private directory is owned by the observer. Where the current evidence is private, record the error class, boot revision and expected outcome without serial identifiers. Preserve the first failed invocation on a controller issue.

To validate the two encodings, compare `gp1_demo.runtime.features` against the private export and the projected reply in [the forecast tests](../../tests/test_inference.py). CPU, RAM and I/O values are visible only for approved capture. Backups must cover both SQLite files. Linux service names and paths come from the unit file. The dedicated actuator socket, policy writer, enrollment, loaded fault and new RAM windows belong only in the disposable VMware flow.


Use the offline trial report to inspect RAM qualification. Service health and rollback confirmation are separate evidence channels. A loopback response cannot certify a completed lease. Switching off a denied feature never gives its write authority to another part of the service. Explicit acceptance of a new profile, provider or UI requires a separate source revision.
