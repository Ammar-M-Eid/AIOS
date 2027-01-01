# Installed four-account observer

## Correlated action evidence

The ordinary four-role observer has no actuation permissions. Its writer now assigns a new incident ID to each denied peer or invalid submission after checking the kernel UID. It stores the decision and reason without retaining an untrusted body or honoring a caller-supplied ID. A connection refused by filesystem permissions never reaches this handler.

The optional disposable CPU lab uses the same writer and independent witness. Set AIOS_LAB_AUDIT=required through the fixture supervisor for the writer, policy process, actor and offline reviewer. Provision distinct gp1-policy and gp1-actor accounts alongside the observer roles. Grant only the submission group to the enrolled lab processes. The writer requires a pinned witness and disjoint service UIDs. The policy can submit decisions and request outcomes. The actor can submit action evidence. Neither can write the witness or the writer’s database. The service receives bounded Unix sequenced packets and uses kernel credentials to select the grammar. The transport cannot request a control operation.

1. Verify the ledger and its [external head](#external-checkpoints-for-the-installed-observer) before interpreting the trace. Find details.incident_id in the policy decision. On an offline verified copy use the bound lookup below with the selected ID. The public recent view is limited to 30 events.
2. Join the separate Rust journal on the validated run and input window. Compare the single policy request, PID and start ticks, resource, amount, actor readback and final prior. A leased reply establishes admission. The separate restored or reconciled entry establishes final readback. Treat a missing closure as unresolved.
3. On interruption preserve the prior lease, permit state and actor journal. Follow [the two-role procedure](../actuator/OPERATOR_REVIEW.md). Only independently eligible approval file owners count. Use the same audited profile for the review process. Archive failed reviews with the case and lease. Compare owner, reviewer, action, readback and the local receipt before closing an incident. The independent service rechecks order and context.
4. If the writer or witness is unavailable, cease admissions and keep pending evidence. The actuator attempts guarded restoration before waiting for a final receipt. An ambiguous local or external commit requires independent reconciliation. A timeout cannot establish a successful write or authorize replay. Review the signed head, retained journal, pending row and actual current setting together before deciding whether any corrective write is justified.

```sql
SELECT id, json_extract(payload, '$.event'), json_extract(payload, '$.details')
FROM events
WHERE json_extract(payload, '$.details.incident_id') = ?
ORDER BY id;
```

The additional lab profile makes no control command available to the monitor, web service, watchdog or writer. Retain the normal OBSERVE_ONLY settings for the demonstration. See the [disposable guest procedure](../tools/vmware/README.md#installed-action-audit) for the controlled experiment.

## External checkpoints for the installed observer

Use a new disposable guest with its own offline host identity. The base service supports the prior local-only installation. Select the witnessed profile explicitly for independent rollback detection. Each profile has a separate history.

1. Restrict a new parent directory on Windows to the witness operator with NTFS ACLs before creating the key. Use Python with cryptography and pywin32. From the checkout run `python -B -m tools.vmware.witness_host PRIVATE_FOLDER` once on a fresh stream. Store the key and SQLite history privately outside all guest snapshots and shared folders. Only an empty ledger matches genesis. Preserve any existing installation for supervised migration.
2. Choose a private channel named `gp1-witness-` followed by 24 random lowercase hex characters. Start `python -B -u -m tools.vmware.witness_host PRIVATE_FOLDER --channel CHANNEL`. Set the second VMware serial port to a named pipe on this computer, endpoint client, other end application, connected at power-on. Use the local pipe prefix `\\.\pipe\` followed by CHANNEL. Reserve the first port for console output. Disable shared folders, networking and serial getty on COM2.
3. Install python3-cryptography. Place only witness.pub at /etc/aios/witness.pub, root-owned 0644 under a root-owned directory. Create the dedicated aios-witness group with no interactive members. Install [the serial rule](85-aios-witness.rules) under /etc/udev/rules.d and [the required profile](aios-anchor.conf) as /etc/systemd/system/aios-audit.service.d/10-witness.conf. Keep the reviewed systemd profile and key outside the writer's write boundary. Reboot. Check kernel mapping to ttyS1, device group and mode, effective service identity and readiness before accepting evidence.
4. The writer verifies the complete chain and checks the current sequence and digest against a fresh signed response before opening admission and before serving requests. A local append waits for a durable host advance before returning success. Each host commit accepts one successor of the current digest. The host retains sequence and digest only. A random nonce binds the signed answer to this request. The service UID and restricted transport control submission. The host checks continuity and cannot establish whether the producer told the truth.
5. Missing or invalid receipts close admission. Check the host, serial link and service logs, then retry the existing stream. A lost answer after host commit permits an exact match on restart. If only the guest committed, retain the unmatched suffix for review. Confirm an exact backup with the original authority and verify the local chain offline before releasing a conflict latch. Preserve the suspect database and lockout. Never enroll a replacement authority to clear a discrepancy. Escalate missing history to the evidence owner.

For the [disposable probe](../tools/vmware/installed_incident.py) reuse the installed audit fixture with the extra group and public key. The boot unit starts the probe as root under its VMware guard. The test deliberately substitutes the database and archives the latch on its dedicated fixture. During the second boot create an empty `paused` marker inside PRIVATE_FOLDER. After poweroff stop the dedicated listener, remove only that marker, then restart with the same private folder and pipe for boots three and four. Compare the host database with the saved phase heads before publishing markers. See [evidence](../documentation/gp1-final/SOFTWARE_ENGINEERING_TEST_REPORT.md#installed-incident-and-checkpoint).

The Windows operator and physical host remain trusted. A malicious peer with channel access can disrupt availability. A coordinated rollback of the host authority and guest, changes to guest code or trust configuration by root, loss of host custody and a separate privileged actuator ledger require additional controls. The host retains digests. Recovery requires an independently preserved copy of the event data.

[aios-monitor.service](aios-monitor.service) runs the collector as aios. [aios-dashboard.service](aios-dashboard.service) serves a bounded read-only projection as aios-dashboard. [aios-watchdog.service](aios-watchdog.service) runs the separate read-only [checker](../gp1_demo/observer_watch.py) as aios-watch. [aios-audit.service](aios-audit.service) runs the independent writer under aios-audit. The monitor requests all three companions. The monitor, watchdog and writer require the dedicated sample mount. The HTTP listener can start before data is available and remains independent during recovery. The installed observer cannot issue actuator permits.

| Directory | Writer and primary group | Reader | Permissions |
|---|---|---|---|
| /var/lib/aios | aios with aios-input | aios-watch via its supplementary aios-input group | 0750 directory, 0640 databases and collector.lock |
| /run/aios-watch | aios-watch with aios-report | aios via its supplementary aios-report group | 0750 directory, 0640 atomic health.json |
| /run/aios-view | aios via its supplementary aios-view group | aios-dashboard with primary group aios-view | 2750 setgid directory, 0640 atomic view.json |
| /var/lib/aios-journal | aios-audit with aios-ledger | aios-watch via its supplementary aios-ledger group | 0750 directory, 0640 audit.sqlite3 |
| /run/aios-submit | aios-audit via its supplementary aios-submit group | aios via its supplementary aios-submit group | 2750 directory, 0660 audit.sock |

Keep these groups exclusive to these services. Grant membership through the units. Keep the locked users' own primary groups private outside systemd. The watchdog can read the local sample and audit databases to verify the current run and hash chain. It cannot append audit rows. The collector records health transitions. The report carries only boot, run, monotonic time and verdict. A missing report or a heartbeat older than three seconds makes health unavailable. Ordinary personal CLI runs retain their private mode 0700 and local watcher.

## Installed audit boundary

Only the installed observation profile submits to [the separate writer](../gp1_demo/audit_writer.py). The [client](../gp1_demo/audit_ipc.py) checks the receiving process UID. The writer checks the kernel UID on every connection. A shared group alone cannot approve a caller. Each Unix sequenced-packet connection accepts one canonical JSON request, at most 32768 bytes. The only operations are a head check, a bounded recent-event projection and append. Only the writer chooses attribution, timestamp, sequence and digest. It accepts observation-only start, stop, state and watchdog messages. It never accepts SQL, paths or administrative verbs.

The writer verifies the entire chain at startup, on append and before returning recent events. It replies with a sequence only after commit. The collector checks writer availability before saving each frame. A missing receipt stops collection. No local writer takes over. An interrupted request can commit before its acknowledgement is lost. Preserve that history and reconcile the previous run. The watchdog independently verifies the persistent chain through its read-only group. The dashboard receives summaries only through the existing expiring view. An authorized producer can still omit events or submit false observations. UID attribution cannot prove their truth.

### Offline provisioning and upgrade

1. Stop the monitor, watchdog, HTTP listener and writer. Confirm the mounted data device and OS inventory before reopening. Use a locked non-login aios-audit account and dedicated groups aios-ledger and aios-submit. The writer's effective group is aios-ledger. Only the watchdog shares read access. Only the collector and writer receive submit membership. The writer has no input, report or view membership.
2. The private journal resides on persistent OS storage outside the collector-owned mount. Provision /var/lib/aios-journal as aios-audit:aios-ledger with mode 0750. On a **brand-new empty pair only**, from /opt/aios as aios-audit with effective group aios-ledger, run the following one time. The daemon always opens existing state.

    ```sh
    umask 027
    python3 -B -c 'from gp1_demo.storage import init_ledger; init_ledger("/var/lib/aios-journal")'
    ```

3. For migration first secure a coherent offline backup of both stores, sidecars, checkpoint and any latch. Resolve hot journals in the original profile. Verify the existing audit chain against a trusted external checkpoint. Install the clean audit.sqlite3 under the new writer and ledger group at 0640. Verify chain, sequence and digest on the destination. Retain the previous verified database under supervisor custody outside the collector directory. Leave all services stopped on mismatch or unresolved history. The installed monitor rejects a legacy co-located journal or lockout, an absent writer and a mismatched empty versus populated pair.
4. Copy [aios-submit.conf](aios-submit.conf) into /etc/tmpfiles.d. Run `systemd-tmpfiles --create /etc/tmpfiles.d/aios-submit.conf`. Confirm the directory has the setgid bit, aios-audit owner and aios-submit group. Install all four service units. Check journal space independently of the data mount. Verify the initial chain, receipt path, fresh collector run and role checks. The personal CLI and explicit actuator experiments retain their private paired storage.

### Recovery

Inspect both service logs and the last trusted checkpoint. Wait for a live receipt after restart. A socket pathname can outlive a crashed writer. A recoverable exit permits bounded systemd retries. After repair, use reset-failed on affected units only when the restart budget was exhausted. Do not interpret a timeout as proof of rollback.

For audit.lockout or exit 78, stop all four services. Preserve the suspect chain, sidecars and latch before any write. Independently compare a known-good offline copy with a protected checkpoint, inspect the missing interval and obtain recorded reviewer approval. Quarantine originals and restore only the authorized copy with the documented permissions. Keep the latch in place until that review is complete. A trusted supervisor must archive the latch, verify the recovered chain and only then authorize restart. Never synthesize history on a failed open. Back up and restore the OS ledger and sample volume as one incident set.

## Dashboard boundary

Only the dashboard service opens the loopback HTTP listener. It consumes the collector's atomic [snapshot](../gp1_demo/projection.py) with no fallback to SQLite, watchdog storage or control sockets. A failed publication can leave the last file in place until it expires. All data endpoints return 503 after expiry or a boot mismatch. The HTML shell stays available. Health and diagnostic lifetimes shrink by the elapsed time since publication. Only OBSERVE_ONLY is accepted. The personal CLI still uses a private dashboard companion.

The dashboard account has no input or report membership. The server listens on 127.0.0.1:8765. Keep /run/aios-view owned by aios:aios-view and the report parent private to its separate roles. A setgid parent ensures temporary files inherit aios-view before atomic replacement. Its service uses an empty capability set, strict filesystem protection, private temporary files and devices, and AF_INET restricted to loopback. The 8765 bind is IPv4 only. After the two-account upgrade, stop the old monitor before starting the HTTP unit so the old listener releases that port. Keep the dashboard account out of actuator, journal, operator and enrollment groups. Loopback callers share the public projection. Operating-system account separation alone cannot identify the person using a browser.

## Provision in the isolated target

Use an unprivileged account to build the detector as described in the [Linux runbook](../gp1_demo/README.md). The guest administrator must verify the persistent deployment, accounts and storage before enabling it. Never run the boot verifier on a workstation. It requests poweroff after the planned checks.

1. Install the Python package directory and executable detector at `/opt/aios/gp1_demo`. Keep the application root-owned and read-only for the service account. Create locked aios, aios-watch, aios-audit and aios-dashboard system accounts with separate primary groups and no login shells. Create dedicated system groups aios-input, aios-report, aios-view, aios-ledger and aios-submit. Keep other users out of all three. Confirm the application and the four unit files are root-owned and protected against service edits. Create an empty mount point with no shadow state on the OS volume. Check ownership and backing device before opening an existing database pair.
2. Provision an exclusive ext4 data volume with an approved stable identifier. In this offline profile only, the unique filesystem label is GP1STATE. The guest filesystem table includes this line.

```text
LABEL=GP1STATE /var/lib/aios ext4 nofail,nodev,nosuid,noexec,x-systemd.device-timeout=8s 0 2
```

3. On a fresh mounted volume provision the root of the state filesystem as aios:aios-input with mode 0750. On upgrade stop all four units first and complete the offline ledger migration. Verify the expected mount and preserve a coherent backup. Validate the existing pair and audit checkpoint as the previous owner. Resolve any hot journal using the existing recovery procedure before migration. Check for unexpected links or additional writers. Set the mounted directory to aios:aios-input with mode 0750 and give samples.sqlite3 and collector.lock that owner and group with mode 0640. Keep other private files private. A pre-existing 0600 database will prevent the checker from reading it. Test all four accounts before enabling the profile.
4. Install all four units in `/etc/systemd/system`. Copy [aios-view.conf](aios-view.conf) into /etc/tmpfiles.d and run `systemd-tmpfiles --create /etc/tmpfiles.d/aios-view.conf`. Check the setgid bit and owner before launching the collector. Run `systemctl daemon-reload`. Enable only aios-monitor.service for multi-user startup after verifying the signed deployment configuration. Examine the generated mount, state volume identity, audit continuity, private ownership, available storage and service status. The label routes a device. It cannot authenticate a substituted disk. Use an operator-maintained volume inventory and a separate audit checkpoint.
5. Query `systemctl show var-lib-aios.mount -p ActiveState -p ActiveEnterTimestampMonotonic` and `systemctl show aios-monitor.service -p ActiveState -p MainPID -p ExecMainStartTimestampMonotonic -p NRestarts`. Compare timestamps on the same boot. A healthy run has the mount active before launch and fresh OBSERVE_ONLY evidence at the local dashboard. Use `systemctl status aios-watchdog.service` and inspect the watchdog journal for repeated failures. Restart the watchdog after correcting its account or access rights. Check that a recent report matches the current boot and run. Restarting the collector should change the run while the checker persists. Check the audit again after recovery. Stop all three units before offline maintenance. The optional placement example remains inactive.

## When the volume is unavailable

The OS may reach multi-user mode because the data mount uses nofail. RequiresMountsFor, the mount binding and explicit ordering gate the monitor. ConditionPathIsMountPoint prevents initializing the underlying OS directory. Expect a failed dependency or inactive service, PID zero, no shadow database and no fresh dashboard data. Check the unit dependency result and the mount's journal separately. Avoid pointing the service at a blank replacement directory.

Keep all state consumers stopped until a supervisor has identified the original disk. On the powered-off fixture, reattach that disk and boot. Verify the private pair, boot and run identity, previous audit prefix and absence of permits. If recovery is incomplete, preserve the directory and follow the [incident runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md). Live hot-removal and device substitution are outside this boot trial.
