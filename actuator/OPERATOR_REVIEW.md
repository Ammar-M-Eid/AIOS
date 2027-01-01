# Pending lease review

## Incident linkage for installed qualification

For a pending lease created under the explicit witnessed lab profile, preserve that profile during review and set AIOS_LAB_AUDIT=required through the same trusted launch context. The pending run, evidence window, process generation and resource identify the original request. The actor obtains its own record UID from the fixed service channel. The reviewer command records failed approval checks, then the distinct owner and reviewer with their case. It records the final readback after reviewing identity and value again. Review and confirmed closure require separate receipts. Keep the pending row and local journal if confirmation is lost. Compare [the incident chain](../deploy/README.md#correlated-action-evidence) against the actual control. A missing acknowledgment can coexist with a completed local operation. Quarantine of foreign or damaged evidence stays offline. No new review verb is exposed to the policy socket.

The experimental actuator refuses to listen while `pending` exists. A service restart, a reboot and an empty marker all preserve that refusal. The Ubuntu monitor boots in OBSERVE_ONLY. None of its service, watchdog, HTTP or model interfaces can request reconciliation.

## Evidence boundary

Recovery is available only on the Linux actuator binary in the supervised lab profile. The supervisor and independent reviewers are trusted. The gate compares file ownership and proposal bytes. It cannot authenticate a human independently of the supervisor. The supervisor must verify the enrolled process, delegated ownership and prior value using incident evidence independent of the local actor before provisioning either approval. Reviewers must reject any unexplained gap. No target write is permitted after reboot, with an old journal format or without a complete record.

## Before review

1. Stop admissions, the collector, the issuing watchdog and the enrolled actuator. Confirm the actor has exited and its private directory is still the exclusively delegated one. Withdraw the original permit. A new enrollment or a copied state directory is a different incident.
2. Preserve the entire private directory and the original enrollment in a protected incident record. Compare the monitor's request history with the VERIFIED journal line and the supervisor's original prior/leased readbacks. Include the boot, device, inode, process start ticks, process credentials and sole leaf membership. A local record alone cannot prove who wrote a value.
3. The resource owner must establish exclusive write ownership continuously since application. A separate reviewer must check that evidence. Stop if another writer might have selected the same number. Identity and value checks cannot distinguish that case. The software assumes a trusted kernel, distinct accounts, exclusive delegated state and a trusted supervisor.
4. Check journal headroom, block quotas and inodes. Protect pending, even if it is empty. An out-of-space failure can leave the prior weight already restored and no completion row. Do not edit the record or issue another proposal to investigate.

## Select exactly one disposition

| Action | Conditions | Effect |
|---|---|---|
| `restore` | The original boot, enrollment, exclusive authority and verified lease still match. The current setting equals the leased value. | The existing guarded actuator rechecks identity, writes only the captured prior and verifies readback. |
| `confirm` | The same identity is present and independent readback already equals the captured prior. | Read-only verification of the control. The operator can close a completed restoration whose pending marker survived. |
| `retire` | Identity is uncertain, evidence is incomplete, another writer intervened, or the machine rebooted. | Quarantine the private enrollment without writing any control. Keep pending in place, preserve the evidence and refuse reuse. This does not establish restoration. |

Only a current, matching record with a complete verification entry is eligible for live reconciliation. Changed PID, boot, group, sole membership, delegate, device, competing value, active permit, active actor, malformed record, old record format or unverifiable log prevents a live write. The actor never takes an operator-supplied prior value. It reads the recorded prior. A restored or reconciled entry prevents reapplying an old restoration. Legacy cases stay blocked for human disposition.

## Two independent approvals

Use the dedicated non-root actuator account on the enrolled guest. The following positional arguments match the existing lab enrollment, including the original withdrawn permit path. Use the specific command for the approved disposition. A review prints a private proposal and exits before any control write.

```text
aios-actuator --review DIR PERMIT POLICY_UID GROUP PID START_TICKS RESOURCE MIN MAX DEVICE restore TICKET
aios-actuator --review DIR PERMIT POLICY_UID GROUP PID START_TICKS RESOURCE MIN MAX DEVICE confirm TICKET
aios-actuator --review DIR retire TICKET
```

Use a new ticket of 4 to 48 ASCII characters with letters, numbers or hyphens. Each operator independently checks the complete proposal, action, prior and live value against the incident record. For a live decision, signing exclusive=yes attests to an exclusive delegation with no competing owner. The enrollment must be continuously protected from other writers during the final check and write.

A trusted supervisor must provision the root-owned directories `/run/aios-review` and `/run/aios-review/ACTOR_UID` on the guest. Neither group nor other may write these directories. Deposit the independently approved exact proposal bytes, including the final newline, as `owner` and `reviewer` in that lane. Each file must have its own distinct, authorized, non-root reviewer UID and the actor's read group, mode 0440, a single regular file link and a modification age of at most 300 seconds. Exclude the actor and policy identities from both roles. The supervisor authenticates each reviewer and provisions the files after review. Use a protected directory per actor, no shared writable path, and remove approvals through the supervisor after the decision. The file ownership check is a local lab gate. External organizational approval and a separately anchored archive remain operator responsibilities.

Invoke the identical command with `--reconcile` in place of `--review`. Keep the watchdog stopped. The tool locks the enrollment, rebuilds the request, checks both approvals and creates a non-overwriting `review-TICKET` receipt. It syncs the receipt and audit intent, then rechecks the evidence and live value. On restore or confirmation, a successful final readback and a synced RECONCILED event precede clearing pending. The receipt contains private incident material. Protect it like the journal.

If a step fails, keep admission closed and collect the receipt, journal and current readback. A failed write or sync may have occurred after restoration. Reinspect with a fresh ticket and use confirm only after independent verification. A retired directory is sealed. A separate fresh enrollment is an independent authorization decision. Never remove a marker as a shortcut. No CLI operation enables control on the default observer.
