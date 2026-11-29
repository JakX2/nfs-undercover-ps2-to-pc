# Native Windows continuation regression coverage

The combined V1043 synthetic fixture now runs under MSVC and GCC in both
legacy and guest-only dispatch modes. It exercises the production third SI
transfer route, alarm/callback returns, held interrupt re-entry, third ACK,
final RFI, IRQ leaf, IPC initialization, STM and IOS Open. All instruction
words, CPU state and device events in this fixture are synthetic.

## Timing correction

The V438 emitter does not increment the guest instruction counter for a
host dispatcher edge. Inner callback/vector/return witnesses already supported
that policy, but several enclosing third-transfer routes still required a
legacy tick. The combined test exposed this first at the post-alarm callback,
then at vector re-entry and final RFI resume.

The enclosing routes now require the exact selected-policy delta: zero for a
host-only edge in guest-only mode, one in legacy mode. Guest instruction visits
still require one tick. The two-instruction IRQ leaf therefore uses cumulative
offsets 1,2,2,3 in guest-only mode and 2,3,4,5 in legacy mode. SI ownership,
saved CPU state, callback identity, poll order and MMIO checks remain required.
The V1220 diagnostic reports the actual cumulative resume delta (1 or 2).
The existing opposite-policy dispatch-tick negative case remains a refusal
under both modes; additional-tick, missing-label, duplicate-dispatch and state
corruption cases also remain refusals.

## Reproduction

On Linux, run each mode with GCC ASan/UBSan:

```sh
NFS_TEST_GUEST_ONLY_DISPATCH=0 python -m unittest discover -s research/native_recomp -p test_v1043_live_third_handoff.py -v
NFS_TEST_GUEST_ONLY_DISPATCH=1 python -m unittest discover -s research/native_recomp -p test_v1043_live_third_handoff.py -v
```

On Windows the same Python test configures Visual Studio 2022 x64 via CMake.
The dedicated `wii-windows-live-startup-continuation.yml` runs both modes on
Windows and Linux, with no proprietary input or owner execution.

Local Linux: both modes passed. Leak detection was disabled because this
workspace runs under ptrace; address and undefined-behavior sanitizers stayed
enabled. The alarm source regression also passed (3 tests). Cross-platform CI
results must be checked separately.

## Original execution boundary

V995 owner run 46296218687 passed the original successful-response branch and
stopped before the next SI transfer. Successful-response ABI census run
46300532619 was requested once after its Linux/Windows source and native
synthetic gates passed. At this checkpoint its authenticated Windows build
is still running. These synthetic continuation results establish neither a
fourth original SI transfer nor a complete native Windows boot.
