# V960 Windows second SI acknowledgement continuation

## Verified original-code boundaries

- V926: original Wii RFI and pending second-vector entry on the full Windows PE.
- V949: original second exception vector and trampoline executed on native Windows. Run 46202728670 passed with vector_visits=34, trampoline_visits=20, boot_verified=0.
- V952: original second dispatcher installation authenticated 193 native instruction labels, 4 direct edges and 1 indirect transition. Installation alone is not execution.
- V953: original Wii second SI dispatcher executed on Linux to handler entry, 152 visits, handler first instruction unexecuted, boot_verified=0. Run 46203938365 passed.
- V955/V962: focused original Wii handler ACK and its immediate helper return passed in Linux split and non-split modes: eight valid original W1C/token-preserved runs per mode, two negative cases per mode, no interpreter fallback or continuous boot. Run 46175555403 passed.

- V954: **verified original Wii second SI dispatcher execution on native Windows**. The private full-image owner-original run [46244891263](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46244891263) passed: `V954_WINDOWS_DISPATCH exit=zero v949_prefix_valid=1 original_dispatcher=1 handler_entry=1 visits=152 handler_instruction_executed=0 boot_verified=0`. The real Windows executable linked and the exact original dispatcher and four OS leaves ran to the handler entry, without executing the handler instruction.

- V960: **verified original Wii second SI acknowledgement on native Windows.** The private full-image owner-original [run 46247327368](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46247327368) passed: `V960_WINDOWS_ACK exit=zero v954_prefix_valid=1 original_w1c=1 next_label=1 saved_fields=38 token_preserved=1 visits=48 reads=3 writes=1 boot_verified=0`. The translated original handler performed write-one-to-clear, preserved the second SI token and reached its next original instruction label. This is not a full handler return or game boot.

**V970 Windows original post-ACK helper return remains unverified.** It has a separate owner-original CI run after the V960 success. Source-only and MSVC synthetic tests do not establish original V970 execution.

## Windows mode and installer

The full Windows builder accepts an explicit monotonic chain of flags:

    --owner-native-rfi --owner-native-second-vector --owner-native-second-dispatch --owner-native-second-ack

The last option requires all predecessors, original input authentication and the os-si-handler-time scope. It cannot be combined with the Windows progression matrix. Earlier modes remain separately selectable.

The V960 Windows installer checks the V954 dispatcher identity, original RFI continuation, unmodified handler entry, exclusive SI device path, and absence of duplicate V958 hooks before invoking the existing V958 original-code installer. It cannot silently bypass original instructions or synthesize an acknowledgement.

## Reproducible tests

Run from the repository root:

    python3 -m unittest discover -s research/native_recomp -p test_windows_second_ack_v960.py -v
    python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_second_ack_v960.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_second_ack_build_v960.py -v
    python3 -m unittest discover -s research/native_recomp -p test_v958_second_ack.py -v

The original-free Windows/Linux source workflow tests the strict chained audit, duplicate/fabricated log rejection, invalid exit and timeout rejection, and fail-closed installation. The separate MSVC workflow compiles and executes the synthetic V958 C++20 witness under guest-only and legacy dispatch modes. Passing these tests does not establish native original execution.

## Owner-original Windows invocation

In authenticated private CI, after staging the pinned NWii translator and original Wii DOL/ELF, run windows_full_build_v426.py with a fresh work directory, --owner-scope os-si-handler-time and all four opt-in flags. The run must produce a linked original Windows x64 PE and a V960_WINDOWS_ACK result with exit=zero, v954_prefix_valid=1, original_w1c=1, next_label=1, saved_fields=38, token_preserved=1 and bounded reads/writes. The builder must also report verified=1 and boot_verified=0.

Original binaries, complete translated code, game-derived instruction words, and private fixtures stay in owner-only runner scratch space. CI deletes them after execution and does not upload those artifacts.

**Boundary:** this is bounded interrupt/hardware initialization, not main, a first frame, frontend, world loading or gameplay.

## V970 original Windows post-ACK scope (prepared, not yet authenticated)

The Windows builder now supports `--owner-native-post-ack`. It requires
`--owner-native-second-ack` and every preceding native RFI/vector/dispatcher
mode. The same compiled Wii original code and V958 exclusive SI device are
used; the V967 env opt-in executes the original helper-return instructions
after the W1C successor. The V970 Windows auditor requires V960's fully
authenticated prefix and the exact V967 terminal boundary in the same log.

Original-free V970 audit and builder tests passed on Windows and Linux
(workflow run 46206328651). The V971 MSVC composed SI/MMIO test passed
in guest-only and legacy modes (run 46206715991); it does not substitute
for a private original-code execution audit.

**Owner gate:** .github/workflows/wii-v970-windows-original-post-ack.yml is
source-only on normal research-branch pushes. Its owner-original job also
requires the private input gate and an explicit push whose commit message
contains the exact `[v970-owner-run]` opt-in tag. Because GitHub Actions
requires a workflow_dispatch file on the default branch, first-time manual
dispatch is not a usable trigger for a research-branch-only workflow. The
push opt-in is the branch-local alternative and should be used only after
V960's original Windows job has passed.

No automatic original Windows V970 run and no game boot are asserted.
