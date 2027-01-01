"""Replay allowlisted installed-guest and recovery evidence offline."""
import argparse
from pathlib import Path

INSTALLED = (
    "AIOS_INSTALLED_V1 first",
    "AIOS_ORDER mount_then_monitor fresh_run observe_only audit_ok first",
    "AIOS_INSTALLED_OK first",
    "AIOS_INSTALLED_V1 again",
    "AIOS_ORDER mount_then_monitor fresh_run observe_only audit_ok again",
    "AIOS_INSTALLED_OK again",
    "AIOS_INSTALLED_V1 missing",
    "AIOS_NO_VOLUME boot_continued no_process no_shadow_state",
    "AIOS_INSTALLED_OK missing",
    "AIOS_INSTALLED_V1 returned",
    "AIOS_ORDER mount_then_monitor fresh_run observe_only audit_ok returned",
    "AIOS_INSTALLED_OK returned",
)

OPERATORS = (
    "AIOS_OPERATORS_V1",
    "AIOS_REVIEW_DENY actor_busy stale_ticks no_write",
    "AIOS_REVIEW_AUTH missing_single_duplicate_mismatch competitor_denied",
    "AIOS_DECISION restore prior_verified receipt_synced pending_clear",
    "AIOS_REPLAY_DENIED restore",
    "AIOS_DECISION confirm prior_verified receipt_synced pending_clear",
    "AIOS_REPLAY_DENIED confirm",
    "AIOS_RETIRE sealed no_actor_write pending_preserved supervised_cleanup",
    "AIOS_REPLAY_DENIED retire",
    "AIOS_OPERATORS_PASS",
)


EXTENDED = (
    "AIOS_OPERATORS_V2",
    OPERATORS[1],
    "AIOS_AUTH_EXPIRED stale_actor_policy_denied",
    *OPERATORS[2:-1],
    OPERATORS[3],
    "AIOS_REPLAY_DENIED memory",
    "AIOS_RESOURCE_REVIEW memory target_prior_verified",
    OPERATORS[3],
    "AIOS_REPLAY_DENIED io",
    "AIOS_RESOURCE_REVIEW io target_prior_verified",
    "AIOS_JOURNAL_BEFORE zero_free no_change pending_empty",
    "AIOS_JOURNAL_ACTIVE zero_free prior_restored pending_preserved",
    "AIOS_JOURNAL_RETRY capacity_returned restart_denied",
    OPERATORS[-1],
)


POLICY = (
    "AIOS_POLICY_V1 observe_only",
    "AIOS_POLICY_SAVED ext4 clean_stop_requested",
    "AIOS_POWEROFF_REQUEST",
    "AIOS_POLICY_REBOOT new_boot same_profile monitor_observe_only",
    "AIOS_START policy cpu.weight 100",
    "AIOS_POLICY_CHECK enrollment",
    "AIOS_CONFIG_DENY absent symlink empty extra duplicate uid bounds resource version mode owner",
    "AIOS_PEERS outsider_blocked shared_group_denied actor_denied root_denied",
    "AIOS_HEALTH_DENY stale_input missing_permit no_lease",
    "AIOS_APPLIED policy 150",
    "AIOS_POLICY_LEASE verified revoked restored pending_clear",
    "AIOS_POLICY_PASS",
    "AIOS_POWEROFF_REQUEST",
)


INSTALLED_POLICY = (
    "AIOS_INSTALLED_POLICY_V1 save observer_only",
    "AIOS_INSTALLED_SAVED root_ext4 separate_monitor_state",
    POLICY[-1],
    "AIOS_INSTALLED_POLICY_V1 activate observer_only",
    *POLICY[4:7],
    "AIOS_ROLE_ACCESS actor_cpu_only policy_monitor_outsider_blocked config_protected",
    *POLICY[7:11],
    "AIOS_WITHDRAWN archived active_lease_interrupted",
    POLICY[-1],
    "AIOS_INSTALLED_POLICY_V1 withdrawn observer_only",
    POLICY[4],
    "AIOS_WITHDRAWN_DENY new_target no_socket no_write",
    "AIOS_INSTALLED_POLICY_PASS prior_preserved",
    POLICY[-1],
)


WATCH = (
    "AIOS_WATCH_V1 first distinct_uids no_caps observer_only",
    "AIOS_WATCH_ACCESS stores_lock_read_only heartbeat_protected cgroup_denied",
    "AIOS_WATCH_STALL expired observer_only collector_alive",
    "AIOS_WATCH_RECOVER new_watcher same_run fresh_health",
    "AIOS_COLLECT_RECOVER dead_run_rejected new_run same_watcher",
    "AIOS_WATCH_OK audit_valid no_permit",
    "AIOS_WATCH_V1 return distinct_uids no_caps observer_only",
    "AIOS_WATCH_ACCESS stores_lock_read_only heartbeat_protected cgroup_denied",
    "AIOS_WATCH_REBOOT fresh_boot fresh_run prior_anchor",
    "AIOS_WATCH_OK audit_valid no_permit",
)


DASHBOARD = (
    "AIOS_DASH_V1 first three_uids no_caps observe_only",
    "AIOS_VIEW_ACCESS snapshot_read_only stores_private report_private signal_denied cgroup_denied socket_denied",
    "AIOS_VIEW_ROUTES five_reads fifteen_writes_denied no_control",
    "AIOS_VIEW_RECOVER new_dashboard collector_and_watch_unchanged",
    "AIOS_VIEW_STALE all_data_closed ui_alive",
    "AIOS_VIEW_FRESH new_collector same_dashboard same_watcher",
    "AIOS_VIEW_HEALTH expired recovered same_dashboard",
    "AIOS_VIEW_OK audit_valid no_permit",
    "AIOS_DASH_V1 return three_uids no_caps observe_only",
    "AIOS_VIEW_ACCESS snapshot_read_only stores_private report_private signal_denied cgroup_denied socket_denied",
    "AIOS_VIEW_ROUTES five_reads fifteen_writes_denied no_control",
    "AIOS_VIEW_REBOOT fresh_boot fresh_run prior_anchor",
    "AIOS_VIEW_OK audit_valid no_permit",
)


AUDIT = (
    "AIOS_AUDIT_V1 initial",
    "AIOS_AUDIT_ROLES four_uids no_caps no_new_privileges observer_only",
    "AIOS_AUDIT_DAC one_writer monitor_ui_private watcher_read_only writer_no_samples cgroup_denied",
    "AIOS_AUDIT_IPC wrong_peer_shared_group malformed duplicate oversized reset_denied head_unchanged",
    "AIOS_AUDIT_STALL unavailable no_local_copy no_optimistic_success",
    "AIOS_AUDIT_RECOVER new_writer fresh_run prior_hash",
    "AIOS_AUDIT_OK verified attributed no_permit",
    "AIOS_AUDIT_OFF initial",
    "AIOS_AUDIT_V1 verify",
    "AIOS_AUDIT_ROLES four_uids no_caps no_new_privileges observer_only",
    "AIOS_AUDIT_DAC one_writer monitor_ui_private watcher_read_only writer_no_samples cgroup_denied",
    "AIOS_AUDIT_BOOT fresh_run prior_anchor",
    "AIOS_AUDIT_OK verified attributed no_permit",
    "AIOS_AUDIT_TAMPER modified_event latched no_listener",
    "AIOS_AUDIT_OFF verify",
    "AIOS_AUDIT_V1 locked",
    "AIOS_AUDIT_LOCK new_boot still_blocked",
    "AIOS_AUDIT_REVIEW backup_checked evidence_saved manual_reopen",
    "AIOS_AUDIT_ROLES four_uids no_caps no_new_privileges observer_only",
    "AIOS_AUDIT_DAC one_writer monitor_ui_private watcher_read_only writer_no_samples cgroup_denied",
    "AIOS_AUDIT_BOOT fresh_run prior_anchor",
    "AIOS_AUDIT_OK verified attributed no_permit",
    "AIOS_AUDIT_OFF locked",
)


# Preserve v1 as historical evidence. A rejection now commits writer-only metadata.
AUDIT_V2 = tuple(line.replace("head_unchanged", "denials_only") for line in AUDIT)

ACTIONS = (
    "AIOS_ACTION_V1 installed offline cpu_only",
    "AIOS_ACTION_IPC two_wrong_peers four_invalid six_unique chain_verified",
    "AIOS_ACTION_AUTH shared_group wrong_uid actor root two_invalid no_write",
    "AIOS_ACTION_JOIN candidate submitted attempt verified leased prior_verified expired",
    "AIOS_ACTION_JOIN candidate submitted attempt verified leased prior_verified fallback",
    "AIOS_REVIEW_DENY actor_busy stale_ticks no_write",
    "AIOS_AUTH_EXPIRED stale_actor_policy_denied",
    "AIOS_REVIEW_AUTH missing_single_duplicate_mismatch competitor_denied",
    "AIOS_DECISION restore prior_verified receipt_synced pending_clear",
    "AIOS_REPLAY_DENIED restore",
    "AIOS_ACTION_REVIEW denials linked distinct_approvers verified_readback receipt pending_clear",
    "AIOS_ACTION_OFF writer_restart exact_head separate_ids observer_no_permit",
    "AIOS_ACTION_HOST existing_history advanced exact_guest_head contiguous_integrity",
)

INCIDENT = (
    "AIOS_INC_V1 trace",
    "AIOS_INC_TRACE watchdog_missing detected denied fallback recovered same_id samples status audit hashes",
    "AIOS_INC_OFF trace",
    "AIOS_INC_V1 offline",
    "AIOS_INC_OUTAGE no_receipt no_listener unchanged no_local_fallback",
    "AIOS_INC_OFF offline",
    "AIOS_INC_V1 resume",
    "AIOS_INC_LIVE new_run prior_hash verified no_permit resume",
    "AIOS_INC_ROLLBACK valid_prefix rejected latched no_listener",
    "AIOS_INC_OFF resume",
    "AIOS_INC_V1 review",
    "AIOS_INC_RECHECK cold_boot latch_removed external_rejection",
    "AIOS_INC_REVIEW evidence_saved exact_host_head restored",
    "AIOS_INC_LIVE new_run prior_hash verified no_permit review",
    "AIOS_INC_OFF review",
    "AIOS_INC_HOST paused restarted two_conflicts contiguous_0_to_26 distinct_heads integrity_ok",
)


def replay(transcript, *, operators=False, policy=False, installed_policy=False, watch=False,
           dashboard=False, audit=False, incident=False, actions=False):
    if actions:
        if (operators or policy or installed_policy or watch or dashboard or audit or incident
                or tuple(transcript.splitlines()) != ACTIONS):
            raise ValueError("expected all correlated lab roles, three outcomes and host continuity")
        return "action-v1"
    if incident:
        if (operators or policy or installed_policy or watch or dashboard or audit
                or tuple(transcript.splitlines()) != INCIDENT):
            raise ValueError("expected four installed boots and independent host evidence")
        return "incident-v1"
    if audit:
        if (operators or policy or installed_policy or watch or dashboard
                or tuple(transcript.splitlines()) not in (AUDIT, AUDIT_V2)):
            raise ValueError("expected writer outage, integrity denial and reviewed return")
        return "audit-v2" if tuple(transcript.splitlines()) == AUDIT_V2 else "audit-v1"
    if dashboard:
        if operators or policy or installed_policy or watch or tuple(transcript.splitlines()) != DASHBOARD:
            raise ValueError("require all dashboard faults and installed return boot")
        return "dashboard-v1"
    if watch:
        if operators or policy or installed_policy or tuple(transcript.splitlines()) != WATCH:
            raise ValueError("expected installed watchdog faults and return boot")
        return "watch-v1"
    if installed_policy:
        if operators or policy or tuple(transcript.splitlines()) != INSTALLED_POLICY:
            raise ValueError("expected installed save, activation and withdrawn boots")
        return "installed-policy-v1"
    if policy:
        if operators or tuple(transcript.splitlines()) != POLICY:
            raise ValueError("expected two ordered policy boots")
        return "policy-v1"
    extended = operators and transcript.startswith(EXTENDED[0])
    expected = EXTENDED if extended else OPERATORS if operators else INSTALLED
    if tuple(transcript.splitlines()) != expected:
        raise ValueError("incomplete, unordered, duplicate or unexpected fault evidence")
    if extended:
        return "operators-v2"
    return "operators-v1" if operators else "installed-v1"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("excerpt", type=Path)
    profile = parser.add_mutually_exclusive_group()
    profile.add_argument("--operators", action="store_true")
    profile.add_argument("--policy", action="store_true")
    profile.add_argument("--installed-policy", action="store_true")
    profile.add_argument("--watch", action="store_true")
    profile.add_argument("--dashboard", action="store_true")
    profile.add_argument("--audit", action="store_true")
    profile.add_argument("--incident", action="store_true")
    profile.add_argument("--actions", action="store_true")
    args = parser.parse_args()
    print(replay(args.excerpt.read_text(encoding="ascii"), operators=args.operators, policy=args.policy,
                 installed_policy=args.installed_policy, watch=args.watch, dashboard=args.dashboard, audit=args.audit,
                 incident=args.incident, actions=args.actions))
