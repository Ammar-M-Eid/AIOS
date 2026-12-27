# Foreground memory qualification

For the later 90-job RAM experiment see the [six-second lease](RAM_WINDOW_RESULTS.md) and [separate CPU enrollment](RAM_PEER_RESULTS.md).

The first long-run boot showed little sustained slowdown in the initial 4 MiB request. An abstention on a fast request says little about whether the gate can detect severe reclaim. This separately identified follow-up changes the request size, holds the frozen rule constant and uses its own boot and disk. Its sensitivity estimates stay separate from the primary three-boot comparison.

Use the matched harness with the explicit --reclaim option. Cover only memory. Keep the 96 MiB competing copy worker, 32 MiB foreground reservation, 25 ms service target, 50 ms schedule, 64 MiB initial high limit and the 128 MiB upper candidate. Read and hash three consecutive 4 MiB ranges per request in the same rotating 96 MiB file-cache working set. Release each mapping before the next. Run the same 16 prior and 90 evaluation requests. The 60-second or longer worker alarm remains a hard stop.

Each of three shuffled blocks includes A, B, C and D. The controls include one no-peer run, one 35 ms artificial delay and a forced lease followed by a fault. The timing signal measures actual job time after the synthetic pause. The prior-only determination uses both high-event deltas and matching PSI. Count decisions also on the untreated B windows. Record pressure, misses, restoration and background work independently. Label a subsequent window as degraded only when 23 or more of 90 scheduled requests miss the 25 ms target. Keep the decision, the action, the predicted loss and the measured response distinct.

This is a supplemental mechanism check prompted by boot 1. Preserve denied actions and every attempted run. Never add these cases to the primary comparisons. One new guest boot cannot validate general sensitivity. Keep the normal runtime read-only.
