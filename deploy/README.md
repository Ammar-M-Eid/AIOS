# Installed observation-only services

[aios-monitor.service](aios-monitor.service) runs the collector as aios. [aios-dashboard.service](aios-dashboard.service) serves a bounded read-only projection as aios-dashboard. [aios-watchdog.service](aios-watchdog.service) runs the separate read-only [checker](../gp1_demo/observer_watch.py) as aios-watch. The monitor requests both companions with Wants. Only the collector and watchdog require the dedicated state mount. The HTTP listener can start before data is available and remains independent during recovery. The installed observer cannot issue actuator permits.

| Directory | Writer and primary group | Reader | Permissions |
|---|---|---|---|
| /var/lib/aios | aios with aios-input | aios-watch via its supplementary aios-input group | 0750 directory, 0640 databases and collector.lock |
| /run/aios-watch | aios-watch with aios-report | aios via its supplementary aios-report group | 0750 directory, 0640 atomic health.json |
| /run/aios-view | aios via its supplementary aios-view group | aios-dashboard with primary group aios-view | 2750 setgid directory, 0640 atomic view.json |

Keep these groups exclusive to these services. Grant membership through the units. Keep the locked users' own primary groups private outside systemd. The watchdog can read the local sample and audit databases to verify the current run and hash chain. It cannot append audit rows. The collector records health transitions. The report carries only boot, run, monotonic time and verdict. A missing report or a heartbeat older than three seconds makes health unavailable. Ordinary personal CLI runs retain their private mode 0700 and local watcher.

## Dashboard boundary

Only the dashboard service opens the loopback HTTP listener. It consumes the collector's atomic [snapshot](../gp1_demo/projection.py) with no fallback to SQLite, watchdog storage or control sockets. A failed publication can leave the last file in place until it expires. All data endpoints return 503 after expiry or a boot mismatch. The HTML shell stays available. Health and diagnostic lifetimes shrink by the elapsed time since publication. Only OBSERVE_ONLY is accepted. The personal CLI still uses a private dashboard companion.

The dashboard account has no input or report membership. The server listens on 127.0.0.1:8765. Keep /run/aios-view owned by aios:aios-view and the report parent private to its separate roles. A setgid parent ensures temporary files inherit aios-view before atomic replacement. Its service uses an empty capability set, strict filesystem protection, private temporary files and devices, and AF_INET restricted to loopback. The 8765 bind is IPv4 only. After the two-account upgrade, stop the old monitor before starting the HTTP unit so the old listener releases that port. Keep the dashboard account out of actuator, journal, operator and enrollment groups. Loopback callers share the public projection. Operating-system account separation alone cannot identify the person using a browser.

## Provision in the isolated target

Use an unprivileged account to build the detector as described in the [Linux runbook](../gp1_demo/README.md). The guest administrator must verify the persistent deployment, accounts and storage before enabling it. Never run the boot verifier on a workstation. It requests poweroff after the planned checks.

1. Install the Python package directory and executable detector at `/opt/aios/gp1_demo`. Keep the application root-owned and read-only for the service account. Create locked aios, aios-watch and aios-dashboard system accounts with separate primary groups and no login shells. Create dedicated system groups aios-input, aios-report and aios-view. Keep other users out of all three. Confirm the application and the three unit files are root-owned and protected against service edits. Create an empty mount point with no shadow state on the OS volume. Check ownership and backing device before opening an existing database pair.
2. Provision an exclusive ext4 data volume with an approved stable identifier. In this offline profile only, the unique filesystem label is GP1STATE. The guest filesystem table includes this line.

```text
LABEL=GP1STATE /var/lib/aios ext4 nofail,nodev,nosuid,noexec,x-systemd.device-timeout=8s 0 2
```

3. On a fresh mounted volume provision the root of the state filesystem as aios:aios-input with mode 0750. On upgrade stop all three units first. Verify the expected mount and preserve a coherent backup. Validate the existing pair and audit checkpoint as the previous owner. Resolve any hot journal using the existing recovery procedure before migration. Check for unexpected links or additional writers. Set the mounted directory to aios:aios-input with mode 0750 and give samples.sqlite3, audit.sqlite3 and collector.lock that owner and group with mode 0640. Keep other private files private. A pre-existing 0600 database will prevent the checker from reading it. Test all three accounts before enabling the profile.
4. Install all three units in `/etc/systemd/system`. Copy [aios-view.conf](aios-view.conf) into /etc/tmpfiles.d and run `systemd-tmpfiles --create /etc/tmpfiles.d/aios-view.conf`. Check the setgid bit and owner before launching the collector. Run `systemctl daemon-reload`. Enable only aios-monitor.service for multi-user startup after verifying the signed deployment configuration. Examine the generated mount, state volume identity, audit continuity, private ownership, available storage and service status. The label routes a device. It cannot authenticate a substituted disk. Use an operator-maintained volume inventory and a separate audit checkpoint.
5. Query `systemctl show var-lib-aios.mount -p ActiveState -p ActiveEnterTimestampMonotonic` and `systemctl show aios-monitor.service -p ActiveState -p MainPID -p ExecMainStartTimestampMonotonic -p NRestarts`. Compare timestamps on the same boot. A healthy run has the mount active before launch and fresh OBSERVE_ONLY evidence at the local dashboard. Use `systemctl status aios-watchdog.service` and inspect the watchdog journal for repeated failures. Restart the watchdog after correcting its account or access rights. Check that a recent report matches the current boot and run. Restarting the collector should change the run while the checker persists. Check the audit again after recovery. Stop all three units before offline maintenance. The optional placement example remains inactive.

## When the volume is unavailable

The OS may reach multi-user mode because the data mount uses nofail. RequiresMountsFor, the mount binding and explicit ordering gate the monitor. ConditionPathIsMountPoint prevents initializing the underlying OS directory. Expect a failed dependency or inactive service, PID zero, no shadow database and no fresh dashboard data. Check the unit dependency result and the mount's journal separately. Avoid pointing the service at a blank replacement directory.

Keep observation stopped until a supervisor has identified the original disk. On the powered-off fixture, reattach that disk and boot. Verify the private pair, boot and run identity, previous audit prefix and absence of permits. If recovery is incomplete, preserve the directory and follow the [incident runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md). Live hot-removal and device substitution are outside this boot trial.
