# V1041: independent admission diagnostic and launch contract

Add a separate audit for the V1040 six-argument policy. Verify the original no-response direct frontier, both bounded queue diagnostics, legacy exact-match result, and independently recompute the admission decision. Reject duplicate markers, false timing-only claims, changes to the occupied slot, invalid callback/type/idle state, and a claimed call execution. The launch contract allows this diagnostic only after the V1021 error-frontier and queue-history flags; it does not turn on the native third transfer. The existing V1038 owner run remains the baseline and avoids another full-image build until its result is known. Source-only CI now passed on both Linux and Windows (run 46298511509).
## Verified original-free audit hardening, 2026-11-29

[Linux/Windows source run 46298511509](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46298511509) **passed on both platforms**. The stricter V1041 verifier now checks timing-tail zero summaries against the two timing-word mismatch bits: a nonzero tail mismatch cannot have both argument and queued time zero, and matching timing words must have agreeing zero summaries. It also requires the V1040 admission witness to be the last record, rejecting extra unscoped host/guest activity. Source tests exercise all three tail mismatch masks (64, 128, 192), valid nonzero tails, exact zero-time admission, contradictory zero flags and forged post-terminal records.

The POSIX launch planner is executed and checked on Linux. Windows runs the same ABI parser/mutation tests and verifies the launch flag/dependency contract by exact source assertions without using a Bash path compatibility layer. This verifies original-free audit correctness, not a new game-execution milestone; V1040's authenticated Windows read-only queue result remains separately recorded in run 46274127615.

## Queue identity and per-word history consistency follow-up

The portable V1041 audit now checks that current and initial occupied-slot
classifications agree with mismatch bit zero, as the Windows V1040 audit
already required. An exact packet match cannot describe an empty slot.
V1045 inherits this requirement before accepting its transfer-return witness.

Conversely, Windows V1040 now enforces the portable auditor's per-word rule:
every bit in `initial_mismatch ^ current_mismatch` must appear in `changed`.
Both audits also reject different initial/current slot classifications when
queue word zero was never observed changing. These constraints follow from
`SiQueueHistory::finish`, which compares both snapshots to the same packet.

Regression cases retain valid full matches after observed timing changes,
stable empty-slot rejection records, and observed slot-kind transitions.
They refuse contradictory records even when those records claim admission
class 1 or carry a subsequent transfer-return marker. This changes audit
validation only; no runtime admission or original execution is enabled.
