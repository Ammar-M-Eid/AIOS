# Installed observation-only unit

[aios-monitor.service](aios-monitor.service) runs the collector and local dashboard under the locked aios account. [aios-watchdog.service](aios-watchdog.service) runs the separate read-only [checker](../gp1_demo/observer_watch.py) as aios-watch. The monitor pulls in the watchdog with Wants so either can recover independently. Both require the dedicated state mount. The installed observer cannot issue actuator permits.

| Directory | Writer and primary group | Reader | Permissions |
|---|---|---|---|
| /var/lib/aios | aios with aios-input | aios-watch via its supplementary aios-input group | 0750 directory, 0640 databases and collector.lock |
| /run/aios-watch | aios-watch with aios-report | aios via its supplementary aios-report group | 0750 directory, 0640 atomic health.json |

Keep both groups exclusive to these services. Grant membership through the units. Keep the locked users' own primary groups private outside systemd. The watchdog can read the local sample and audit databases to verify the current run and hash chain. It cannot append audit rows. The collector records health transitions. The report carries only boot, run, monotonic time and verdict. A missing report or a heartbeat older than three seconds makes health unavailable. Ordinary personal CLI runs retain their private mode 0700 and local watcher.

## Provision in the isolated target

Use an unprivileged account to build the detector as described in the [Linux runbook](../gp1_demo/README.md). The guest administrator must verify the persistent deployment, accounts and storage before enabling it. Never run the boot verifier on a workstation. It requests poweroff after the planned checks.

1. Install the Python package directory and executable detector at `/opt/aios/gp1_demo`. Keep the application root-owned and read-only for the service account. Create locked aios and aios-watch system accounts with separate primary groups and no login shells. Create two empty system groups named aios-input and aios-report. Confirm the application and both unit files are root-owned and protected against service edits. Create an empty mount point with no shadow state on the OS volume. Check ownership and backing device before opening an existing database pair.
2. Provision an exclusive ext4 data volume with an approved stable identifier. In this offline profile only, the unique filesystem label is GP1STATE. The guest filesystem table includes this line.

```text
LABEL=GP1STATE /var/lib/aios ext4 nofail,nodev,nosuid,noexec,x-systemd.device-timeout=8s 0 2
```

3. On a fresh mounted volume provision the root of the state filesystem as aios:aios-input with mode 0750. On upgrade stop both units first. Verify the expected mount and preserve a coherent backup. Validate the existing pair and audit checkpoint as the previous owner. Resolve any hot journal using the existing recovery procedure before migration. Check for unexpected links or additional writers. Set the mounted directory to aios:aios-input with mode 0750 and give samples.sqlite3, audit.sqlite3 and collector.lock that owner and group with mode 0640. Keep other private files private. A pre-existing 0600 database will prevent the checker from reading it. Test both accounts before enabling the profile.
4. Install both units in `/etc/systemd/system`. Run `systemctl daemon-reload`. Enable only aios-monitor.service for multi-user startup after verifying the signed deployment configuration. Examine the generated mount, state volume identity, audit continuity, private ownership, available storage and service status. The label routes a device. It cannot authenticate a substituted disk. Use an operator-maintained volume inventory and a separate audit checkpoint.
5. Query `systemctl show var-lib-aios.mount -p ActiveState -p ActiveEnterTimestampMonotonic` and `systemctl show aios-monitor.service -p ActiveState -p MainPID -p ExecMainStartTimestampMonotonic -p NRestarts`. Compare timestamps on the same boot. A healthy run has the mount active before launch and fresh OBSERVE_ONLY evidence at the local dashboard. Use `systemctl status aios-watchdog.service` and inspect the watchdog journal for repeated failures. Restart the watchdog after correcting its account or access rights. Check that a recent report matches the current boot and run. Restarting the collector should change the run while the checker persists. Check the audit again after recovery. Stop both units before offline maintenance. The optional placement example remains inactive.

## When the volume is unavailable

The OS may reach multi-user mode because the data mount uses nofail. RequiresMountsFor, the mount binding and explicit ordering gate the monitor. ConditionPathIsMountPoint prevents initializing the underlying OS directory. Expect a failed dependency or inactive service, PID zero, no shadow database and no live dashboard. Check the unit dependency result and the mount's journal separately. Avoid pointing the service at a blank replacement directory.

Keep observation stopped until a supervisor has identified the original disk. On the powered-off fixture, reattach that disk and boot. Verify the private pair, boot and run identity, previous audit prefix and absence of permits. If recovery is incomplete, preserve the directory and follow the [incident runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md). Live hot-removal and device substitution are outside this boot trial.
