# V975 native Windows original second SI handler time return

## Authenticated original Windows V975 completion

As of 2026-11-29, owner-original native Windows V954 passed in
[run 46244891263](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46244891263),
executing 152 translated original Wii dispatcher instructions, all four
shared original leaves, and stopping at original handler entry.

Owner-original native Windows V960 then passed in
[run 46247327368](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46247327368):
48 original handler visits, three reads, one write-one-to-clear, 38 saved
context fields, one preserved exclusive SI token, and the next original
instruction label.

The original Windows V970 post-ACK completion-helper return **passed**
in authenticated [run 46255546507](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46255546507)
at commit `956c8988922c8816799765dd815ffe020583936b`: V967 helper return
130 native visits after the acknowledged SI event, 38 saved CPU fields,
and one preserved exclusive SI token. The original Windows executable
linked and launched with `synthetic=0 verified=1 boot_verified=0`.

The original Windows V975 later handler time return **PASSED** in
[owner-original run 46259897812](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46259897812),
using commit 5f2c5c7f204e0070d58a14742e62fb32b2d336fe.
The original Wii DOL/ELF was authenticated, translated and linked to
a native Windows x64 executable. One original process produced:

    V426_WINDOWS_LINK linked=1 platform=windows-x64 synthetic=0 boot_verified=0
    V958_ACK_RESULT original_w1c=1 next_label=1 saved_fields=38 token_preserved=1 visits=48 reads=3 writes=1 boot_verified=0
    V967_POST_ACK_RESULT original_helper_return=1 saved_fields=38 token_preserved=1 visits=130 handler_instruction_executed=0 boot_verified=0
    V975_TIME_RESULT original_time=1 original_leaves=3 unchanged_msr=2 saved_fields=38 token_preserved=1 visits=44 handler_instruction_executed=0 boot_verified=0
    V975_WINDOWS_SECOND_TIME exit=zero v970_prefix_valid=1 original_time_return=1 original_leaves=3 unchanged_msr=2 saved_fields=38 token_preserved=1 visits=44 handler_instruction_executed=0 boot_verified=0
    V426_WINDOWS_START synthetic=0 verified=1 boot_verified=0

This independently verifies the original later time helper, three OS leaves,
two MSR writes and preserved 38-field CPU frame/second SI token. It is
not an original boot or first frame. The *newer* phase-local per-site
guard was committed after this authentic original owner run and still needs
original-code validation; synthetic MSVC/GCC validation passed separately.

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

## Nested completion integrity and separately staged later guard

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
game-code execution; the **V970 original recovery passed at an earlier
runtime commit**, and the later V975 owner-original Windows run independently passed at its prior runtime commit. The newer phase-local census still needs original-code validation.

The later V975 time return now also has a **phase-local per-site census**:
the public bounded call tracker records visits to each authenticated
PowerPC call and MSR instruction, and the second time call snapshots these
counts. V975 requires *one additional visit* to each of its three OS leaves
and each of the two MSR sites. This catches a later helper that retains
all four original calls and returns, but omits Disable's MSR write and
executes Restore's MSR write twice, preserving the old numeric totals. The original-free `post-time-repeat-restore` case must
fail at stage four with `kind=10`, without a V975 success marker.

This later guard is staged in
[commit c3bbfda](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/c3bbfda3191de8bc481d468d84ea5e135f90a374).
It postdates the independently verified V970 run and the previously
queued owner-original V975 attempt; neither can certify the newer guard.
Its GCC and MSVC synthetic validations **passed** in
[MSVC run 46263206619](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46263206619)
and [GCC integration run 46263442867](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46263442867).
The latest phase-local gate has still not been independently executed
against the original Wii game on Windows.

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
\`[v975-owner-run]\` research-branch push marker. Its prerequisite V970 original Windows execution
is now independently verified at the earlier seven-edge recovery commit;
V975 source gates and the original owner run passed in run 46259897812. Only the newer phase-local guard's original-code validation remains outstanding.

All original Wii executables, generated translated source, game-derived
instruction words and game assets remain private. Cleanup executes even on
failure, and no proprietary artifact is uploaded.

## Boundary

V975 is original-verified as a bounded interrupt time-helper return with three original OS leaves and two preserved MSR writes.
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
earlier V976 fixture alone could not prove original code execution; the later authenticated V975 Windows run above now does. No game code was embedded in the public fixture.
