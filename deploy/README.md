# Installed observation-only unit

[aios-monitor.service](aios-monitor.service) is a systemd profile for Linux with a separate filesystem at `/var/lib/aios`. The private state directory belongs to the non-login aios user and group with mode 0700. The unit starts the collector, local read-only dashboard and watchdog, with an empty capability set. The lab actor has no installation dependency on this unit. Normal command-line runs can still use a personal private directory.

## Provision in the isolated target

Use an unprivileged account to build the detector as described in the [Linux runbook](../gp1_demo/README.md). The guest administrator must verify the persistent deployment, accounts and storage before enabling it. Never run the boot verifier on a workstation. It requests poweroff after the planned checks.

1. Install the Python package directory and executable detector at `/opt/aios/gp1_demo`. Keep the application root-owned and read-only for the service account. Create the locked aios service account with its own group and no login shell. Create an empty mount point with no shadow state on the OS volume. Check ownership and backing device before opening an existing database pair.
2. Provision an exclusive ext4 data volume with an approved stable identifier. In this offline profile only, the unique filesystem label is GP1STATE. The guest filesystem table includes this line.

```text
LABEL=GP1STATE /var/lib/aios ext4 nofail,nodev,nosuid,noexec,x-systemd.device-timeout=8s 0 2
```

3. Install the supplied unit in `/etc/systemd/system`. Enable it for multi-user startup after verifying the signed deployment configuration. Examine the generated mount, state volume identity, audit continuity, private ownership, available storage and service status. The label routes a device. It cannot authenticate a substituted disk. Use an operator-maintained volume inventory and a separate audit checkpoint.
4. Query `systemctl show var-lib-aios.mount -p ActiveState -p ActiveEnterTimestampMonotonic` and `systemctl show aios-monitor.service -p ActiveState -p MainPID -p ExecMainStartTimestampMonotonic -p NRestarts`. Compare timestamps on the same boot. A healthy run has the mount active before launch and fresh OBSERVE_ONLY evidence at the local dashboard. The optional placement example remains inactive.

## When the volume is unavailable

The OS may reach multi-user mode because the data mount uses nofail. RequiresMountsFor, the mount binding and explicit ordering gate the monitor. ConditionPathIsMountPoint prevents initializing the underlying OS directory. Expect a failed dependency or inactive service, PID zero, no shadow database and no live dashboard. Check the unit dependency result and the mount's journal separately. Avoid pointing the service at a blank replacement directory.

Keep observation stopped until a supervisor has identified the original disk. On the powered-off fixture, reattach that disk and boot. Verify the private pair, boot and run identity, previous audit prefix and absence of permits. If recovery is incomplete, preserve the directory and follow the [incident runbook](../documentation/gp1-final/SOFTWARE_ENGINEERING_RUNBOOK.md). Live hot-removal and device substitution are outside this boot trial.
