# V974: Windows native second-dispatch installation recovery

Status as of 2026-11-29. This is a source-only engineering record, not
evidence of game boot. Never commit or upload original Wii binaries,
disassembled/translated game code, authentic instruction words, or private logs.

## Authenticated evidence

- Windows V926 original RFI succeeded (full original PE, pending second vector).
- Windows V949 original second exception vector/trampoline succeeded twice
  (38 saved integer context fields, 34 vector and 20 trampoline visits).
- Linux V953 original second SI dispatcher reached handler entry at 152
  genuine native visits, with the handler instruction not executed.
- Windows V954 owner-original run 46205077855 FAILED during
  second_dispatch_observer installation, after V926 and V939 installed.
- Windows V960 owner-original run 46205695385 failed at the same V954
  installer, before reaching second ACK installation or execution.
  These failures do not disprove V949's authenticated Windows execution.

## Source-level repairs and verified regression gates

1. V951's original Linux-oriented label patcher assumed ++inst_count directly
   after the label. Windows V926 preserves a pre-tick scheduler-return observer
   on original OSDisable/OSRestore shared leaf entries. Commit 626a6807
   admits only that exact original-free Windows observer at those two root
   labels, without moving or omitting the original instruction tick.
   V951 Linux and Windows source tests passed. Real original Windows V954
   execution still requires the owner-original result.
2. V960's original-free preflight had incorrectly assumed one SI transfer-state
   test and one ACK phase test. The actual existing V777 read/write binding
   has 2 transfer-state checks; V672's checked read, checked write, and invalid
   access paths have 3 ACK-phase checks. Commits 86847a13 and c6159cd
   correct these exact cardinalities and add a real V524/V529/V672/V777
   composed-source test. Linux and Windows V960 source tests passed.
3. V972 synthetic MSVC tests had assumed a legacy single host dispatch tick.
   Under guest-only policy a host-only indirect dispatch has zero additional
   guest ticks. Commit 7214ebc5 corrected the fixture; the native MSVC
   guest-only and legacy tests both passed in run 46245066935.

## Execution controls

The expensive V954, V960, and V970 native owner-original Windows workflows
are now source-only on ordinary branch pushes. Running a private-original job
requires the repository's existing private-input gate plus an explicit tagged
research-branch push:

- V954: [v954-owner-run]
- V960: [v960-owner-run]
- V970: [v970-owner-run]

Each later stage requires its earlier native execution to be independently
verified. Do not schedule V960 merely because its source tests pass.

The V954 failure collector publishes only an allowlisted refusal *category*
from its private stage log; all game-derived bytes and the complete generated
code remain in private runner scratch and are deleted after the job.

## Reproduction (original-free)

    python3 -m unittest discover -s research/native_recomp -p test_v951_second_dispatch.py -v
    python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_second_dispatch_v954.py -v
    python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_second_ack_v960.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_second_dispatch_build_v954.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_second_ack_build_v960.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_owner_gates_v974.py -v

These are source and synthetic tests. A passing test does not certify
original Windows dispatcher execution, original Windows W1C, boot, front-end,
first rendered frame, world loading or gameplay.

## Build-stage reporting follow-up

`run_stage` previously interpreted every child exit code 124 as a host
timeout. It now uses `command`'s explicit deadline-expiry witness, as the
native launch auditor already does. A child returning 124 is a failed
stage; only an expired host deadline produces the timeout category.
The runner also flushes a stage-start marker before each command and a
bounded failure marker on nonzero exit. Command output remains in private
scratch logs; no arguments, file paths or compiler output are published.

Real subprocess regression tests cover success, exit 7, exit 124 and an
actual deadline expiry, including separation of private stdout/stderr from
public stage markers. Local Linux validation: 229 Windows-related tests
collected, 228 passed and one COFF cross-compiler test skipped because the
toolchain was unavailable. Reproduce with:

    python3 -m unittest discover -s research/native_recomp -p 'test*windows*.py' -v

This reporting fix does not establish a new original-code execution
milestone and does not affect an already-running workflow's checked-out code.

## Verified native Windows V954 milestone, 2026-11-29

The authenticated owner-original Windows job [46244891263](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46244891263) has now **passed** with `V954_WINDOWS_DISPATCH exit=zero v949_prefix_valid=1 original_dispatcher=1 handler_entry=1 visits=152 handler_instruction_executed=0 boot_verified=0`. The compiled original x64 image linked and the complete native V949/V954 audit succeeded. Its original handler instruction was not executed, so this is not V960, main or game boot.

V960 second-token W1C and V970 post-ACK helper return require distinct authenticated Windows runs. The V960 workflow has an explicit, source-tested `[v960-owner-run]` research-branch push marker and the existing owner-private input gate. Once V954 was verified, one tagged V960 owner-original attempt was authorized. The stage failure counters from adb8b61f and the numeric-only native compiler error diagnostics from 4d69adda preserve private game-code confidentiality during the run.
