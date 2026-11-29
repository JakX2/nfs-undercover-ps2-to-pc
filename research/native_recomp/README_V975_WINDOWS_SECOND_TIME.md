# V975 native Windows original second SI handler time return

## Verified predecessor and unverified continuation

As of 2026-11-29, owner-original native Windows V954 passed in
[run 46244891263](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46244891263),
executing 152 translated original Wii dispatcher instructions, all four
shared original leaves, and stopping at original handler entry.

Owner-original native Windows V960 then passed in
[run 46247327368](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46247327368):
48 original handler visits, three reads, one write-one-to-clear, 38 saved
context fields, one preserved exclusive SI token, and the next original
instruction label.

V970's separate original Windows post-ACK helper return is still under
verification. V975 **must not** be marked original-executed until a
separate authentic private Windows full-image run passes V970 and V975
in the same process. V975 source tests do not establish original execution.

## Native implementation

The V975 mode extends, rather than replaces, the V960 original handler.
The existing Linux original-code installer
\`prepare_v975_second_time.install\` verifies original DOL/ELF words and
direct edges, preserves already-patched original instruction labels, and
extends the private V958 expectation header with V975 original time geometry.

\`prepare_windows_second_time_v975.py\` refuses missing or altered original-
free runtime headers, missing V958 SI MMIO ownership, duplicate V975 hooks,
or unverified V958 predecessor composition. Its public refusal categories
cannot print private path names, original code or registers.

\`windows_second_time_v975.py\` requires all V926 RFI, V939 vector,
V951 dispatcher, V958 W1C and V967 post-ACK results from the SAME
Windows native process before accepting a single bounded result:

    V975_TIME_RESULT original_time=1 original_leaves=3 unchanged_msr=2 saved_fields=38 token_preserved=1 visits=<bounded> handler_instruction_executed=0 boot_verified=0

The builder opt-in is the complete, ordered flag chain:

    --owner-scope os-si-handler-time --owner-native-rfi --owner-native-second-vector --owner-native-second-dispatch --owner-native-second-ack --owner-native-post-ack --owner-native-second-time

All predecessor modes and synthetic runs remain opt-in isolated.

## Nested completion guard (staged, not original-executed)

The public V958 runtime now refuses the V975 seven-edge call-route mode if
its earlier post-ACK completion returns without all six entries, six matched
returns and two unchanged, authenticated MSR writes. The three nested OS
leaves belong to the *earlier* completion; V975 must subsequently execute
the separate handler time helper and its three shared leaves.

The original-free V984 C++ fixture now exercises both time-helper paths
before reporting V975/V981 success. A separate `post-time-skip-leaves` route
returns early from the completion, and must fail with stage-4 `kind=9`
before any V967 or V975 success marker. GCC sanitizer and native MSVC
checks are submitted to CI. Their outcome does not establish original
game-code execution; the V970 recovery and V975 original run remain
separately authenticated milestones.

## Automated source validation

    python3 -m unittest discover -s research/native_recomp -p test_windows_second_time_v975.py -v
    python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_second_time_v975.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_second_time_build_v975.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_owner_gates_v974.py -v

Source CI checks both Linux and Windows, including actual V926/V951
Windows shared-OS-leaf patch composition, original-free V958 header
provenance, changed/missing signatures, forged log markers, incorrect tick
or saved-frame evidence, extra activity, nonzero exits, and timeouts.

There is exactly **one** canonical V975 private owner workflow:
\`.github/workflows/wii-v975-windows-original-time.yml\`. It runs only source
gates for ordinary pushes. A private full-original run additionally requires
the repository's existing authenticated DOL/ELF gate and the explicit
\`[v975-owner-run]\` research-branch push marker. It must not be used until
the authentic Windows V970 milestone is independently verified.

All original Wii executables, generated translated source, game-derived
instruction words and game assets remain private. Cleanup executes even on
failure, and no proprietary artifact is uploaded.

## Boundary

V975, when eventually original-verified, will be a bounded interrupt time-
helper return with three original OS leaves and two preserved MSR writes.
It is **not** an original \`main\`, completed game boot, rendered frame,
frontend, world load, physics loop or playable PC port.

## V976 native MSVC guarded-code compilation

The [V976 original-free Windows MSVC run 46249807173](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46249807173)
PASSED with the real public V958 C++20 SI header compiled with
\`UNDERCOVER_V975_PRIVATE_TIME\` enabled and synthetic time/call/MSR geometry:

    V976_MSVC_TIME_COMPILE mode=guest_only compiled_time=1 ack=1 post=1 time_executed=0 original_execution=0
    V976_MSVC_TIME_COMPILE mode=legacy compiled_time=1 ack=1 post=1 time_executed=0 original_execution=0

This covers the guarded C++ time helper compilation under both guest-only
and legacy host-dispatch tick policies and preserves the earlier ACK/post-ACK
smoke tests. The synthetic time helper itself was not executed, and the
original Wii V975 time return remains unverified. No game code was embedded
in the public fixture.
