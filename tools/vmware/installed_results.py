"""Check the allowlisted four-boot and supervised actor transcripts offline."""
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


def replay(transcript, *, operators=False):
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
    parser.add_argument("--operators", action="store_true")
    args = parser.parse_args()
    print(replay(args.excerpt.read_text(encoding="ascii"), operators=args.operators))
