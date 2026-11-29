# V1040 Windows original-free SI queue and transfer admission audit

**Status, 2026-11-29:** Authenticated owner-original Windows read-only audit
**passed** in [run 46274127615](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274127615),
following successful Linux and Windows source gates. It reached the original
fourth SI transfer callsite; the transfer itself remains unexecuted.

## Original Windows predecessor

Authenticated [V981 Windows run 46264904581](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46264904581)
built/linked and executed the original game through the fourth SI
transfer-call boundary: V960 second-ACK 48 visits, V967 helper return
130 visits, V975 later time-helper 44 visits, V981 frontier 15 visits.
The fourth transfer was **not executed**, because the original census
reported type=1, idle=1, callback_known=1, queue_match=0, admitted=0.

## Read-only V1040 contract

The native runtime already implements SiQueueHistory and the original-free
V1036/V1040 six-argument classifier. It distinguishes a truly invalid
queue packet from an otherwise valid, unmodified, occupied queue slot
whose only differing fields are the two higher-level timing words.

windows_transfer_abi_v1040.py requires the original V975 Windows prefix
and then exactly four ordered records from one process:

1. V1034_QUEUE_DETAIL (bounded mismatch mask and slot classification)
2. V1037_QUEUE_HISTORY (initial/current mismatch, changed-slot bits, samples)
3. V981_TRANSFER_FRONTIER (original callsite reached but not executed)
4. V1040_TRANSFER_ABI (full-match or timing-tail admission class)

Admission class 1 requires the original eight-field queue match.
Admission class 2 requires original type, idle and known callback,
an occupied and unchanged slot, identical initial/current mismatch
and only bits 6/7 of the mismatch mask set.
Other conditions produce class 0. The Python auditor recomputes these classifications, verifies that
first-word slot identity agrees with the low mismatch bit, that a stable
slot retains the same initial/current mismatch, and that timing-zero
summaries cannot contradict the timing-word difference mask. It also
refuses duplicated, reordered, nonzero-exit and unscoped records. It never writes a queue field,
guesses a game address, or executes an SI transfer.

## Source-only commands

    python3 -m unittest discover -s research/native_recomp -p test_windows_second_time_v975.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_second_frontier_v981.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_transfer_abi_v1040.py -v

Dedicated workflow: wii-v1040-windows-abi-source.yml.
Linux and Windows use only original-free synthetic trace records.
No private DOL/ELF, game assets, translated game code or raw
owner execution logs are included.

The independently gated V1040 owner-original workflow is implemented
and runs only on explicit `[v1040-owner-run]` opt-in with private owner
secrets, pinned translator and unconditional original-code cleanup.
The first owner-run request is described below. Its subsequent authenticated
read-only ABI classification is verified, but no fourth SI transfer execution
milestone has been promoted.
Reaching the fourth SI call with an admission class does not prove
complete transfer execution, native boot, a rendered frame or gameplay.

## First owner-original audit request

On 2026-11-29, after the V1040 Linux and Windows source checks both
passed in run 46270463305, the branch authorized one bounded private
owner-original V1040 census through the explicit commit-message gate.
The strict same-process audit subsequently **passed** in
[Windows run 46274127615](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274127615):

    V1040_WINDOWS_ABI exit=zero v975_prefix_valid=1 original_transfer_callsite=1 mismatch_mask=192 queue_changed=0 admission=2 timing_only=1 unchanged_slot=1 visits=15 call_executed=0 boot_verified=0

The observed mismatch is **0xC0**: only the two timing-tail words differ.
The original queue slot is unchanged and the admission classifier reports
class 2. This is a verified *classification*, not proof that the original
fourth SI transfer can be executed safely. In particular, keep the transfer
call gated until live argument provenance/liveness and callback continuity
have been separately established. Neither original boot nor graphics/gameplay
has been demonstrated.
