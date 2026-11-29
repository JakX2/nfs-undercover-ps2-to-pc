# V993 Windows native shared completion: authenticated original execution

**Status, 2026-11-29: VERIFIED.** Authenticated [owner Windows run 46274867183](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274867183) passed Linux and Windows source gates and the private original-game Windows x64 translation, link, execution and strict same-process audit. Public terminal:

    V993_WINDOWS_SHARED exit=zero v960_prefix_valid=1 original_shared_time=1 original_helper_return=1 original_leaves=3 unchanged_msr=2 saved_fields=38 token_preserved=1 shared_visits=44 helper_visits=167 handler_instruction_executed=0 boot_verified=0

The real original shared-time routine and completion helper returned with three verified OS/time leaves, two distinct MSR sites, 38 preserved state fields and the SI token held. The earlier failed owner run 46264980078 and the [diagnostic run 46269669993](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46269669993) established that the real prior completion-to-nested-time call introduces additional authenticated edge bit 2; the corrected V989 proof requires the genuine 0xf7 cumulative mask rather than the single-time-only 0xf3 mask. The successful owner result was independently gated after [original-free source run 46274736467](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274736467) passed.

**Limits:** V993 is an additional original shared-success branch, not an advancement of the seven-edge V981 direct-transfer path. The earlier [V981 owner run 46264904581](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46264904581) independently reached the fourth SI callsite with queue mismatch and no executed transfer. V993 does not establish a completed original handler dispatch, game main, frontend, frame, boot or gameplay. The owner originals and translated game code remain private.

## Why a separate eight-edge mode?

The Wii V988 research authenticated a *second* original successful-response
completion call into the already verified system-time helper. The earlier
V970 seven-edge experiment now has independently verified native Windows
post-ACK execution, while V993 is now a separately verified original-code continuation.

V993 uses the existing V989 shared-time route to admit the additional
authenticated direct call. It does not modify the seven-edge V970 option
and does not bypass the original PowerPC call, the exclusive SI token,
the preserved CPU context or the native translated game instruction.

## Windows implementation

**Original-code response-path prerequisite:** The base Windows SI test
profile has all four ports absent, which reproduces the bounded
no-response branch observed in the V970 recovery. That is not an
appropriate witness for V993's *successful-response* shared-time call.
V993 alone now selects the existing original-free V1012
`port1-present` host profile: port 0 remains absent (preserving the
cold discovery), port 1 gives the synthetic type response `090000`,
ports 2/3 remain absent, and the original source program must still
issue every SI request.

**Scope detail:** The existing `requires_si_profile()` contract maps
external-original scopes, including `os-si-handler-time`, to the
`os-dsp-return` profile family. That function already returns true in the
original Windows owner route. V520 also installs the SI session and native
tick hooks. V993 therefore only selects the pre-existing V1012 port-1
response data in the existing profile-file creation branch. The earlier
attempt to widen that branch was redundant and has been reverted.
All seven-edge original Windows owner profiles retain their defaults. No Wii game instruction, queue item, result,
callback or original device state is injected. All seven-edge V970/V975
runs retain their previous all-absent default and exact data.

- prepare_windows_shared_completion_v993.py validates the unchanged Windows
  V960 predecessor and delegates once to the existing privately authenticating
  prepare_v975_second_time installer with shared=True.
- windows_full_build_v426.py has a distinct, default-disabled
  owner_native_shared_post_ack option requiring the earlier original RFI,
  second vector, dispatcher, acknowledgement and post-ACK stages.
  Synthetic inputs, progression mode and the later V975/V981 paths are refused.
- windows_shared_full_build_v993.py reuses the established NWii translator,
  MSVC x64 native executable, original Windows memory/runtime and headless
  execution path. It provides no alternate interpreter or scripted return.
- windows_shared_completion_v993.py verifies three ordered markers in one
  native process: original V958 acknowledgement, V989 shared-time return,
  and original V967 completion-helper return. It rejects duplicated,
  reordered or forged markers, extra scoped events and nonzero/timeout exits.

Expected success markers, with private numerical values redacted:

    V958_ACK_RESULT original_w1c=1 next_label=1 ...
    V989_SHARED_TIME_RESULT original_time=1 leaves=3 unchanged_msr=2 ...
    V967_POST_ACK_RESULT original_helper_return=1 ... boot_verified=0

The public V958 call witness also checks the *distinct* original shared-call
coverage mask 0xf3 for a minimal single-time-call path and 0xf7 for
the genuine earlier-then-later nested-time path. Both require two
unique MSR sites (mask 0x03). The V993 owner retry 46269669993
demonstrated edge_bits=247 (0xf7), msr_bits=3, four call
entries/returns and two MSR writes. Edge bit 2 is the earlier
authenticated completion-to-nested-time call, while bit 7 is the
later V989 shared-time call. The original failure was the cumulative
mask expectation omitting this earlier legitimate edge.

The corrected guard snapshots the prior edge-2 count, three OS-leaf
visits and two distinct MSR-site visits before the second call.
An opt-in bounded V989_SHARED_PRELUDE diagnostic reports only prior
call class (0, 1, or repeated), three-leaf and MSR-census agreement,
and an unexpected edge-3 Boolean. The separate V989 phase-2 diagnostic
now compares the cumulative mask against the exact prior-call class. It
requires at most one complete prior call and one new visit to every
nested leaf and MSR site during the second interval, with the original
call/return, depth, token and MSR totals unchanged. A synthetic
negative case executes every authenticated call and return, but suppresses
Disable's MSR instruction and executes Restore's MSR instruction twice.
Its call and MSR *totals* match, while the distinct MSR-site witness
correctly rejects the substitution.

## Reproducible, original-free checks

    python3 -m unittest discover -s research/native_recomp -p test_windows_shared_completion_v993.py -v
    python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_shared_completion_v993.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_shared_build_v993.py -v
    python3 -m unittest discover -s research/native_recomp -p test_v990_composed_shared.py -v
    python3 -m unittest discover -s research/native_recomp -p test_v989_shared_time.py -v

The [V993 original-free source workflow run 46263442787](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46263442787)
**PASSED** on Linux and Windows. GCC sanitizers covered the synthetic
shared-time path and native MSVC x64 compiled and executed both guest-only
and legacy modes, including the repeated-MSR-site refusal. All tests had
`original_execution=0`.

The GitHub workflow wii-v993-windows-original-shared-completion.yml executes
source checks on Windows and Linux. Its private owner-original Windows job
is disabled during ordinary pushes. That job additionally requires the
existing authenticated owner DOL/ELF gate and the explicit
[v993-owner-run] research-branch push marker.

## Windows predecessor source audit correction

The first tagged source-run regression incorrectly treated a second bounded
SI write as inherently invalid. The established V960 auditor authenticates
`original_w1c=1` and bounds `reads+writes<=128`; it intentionally does
not require `writes==1`. The V993 regression now accepts `reads=3 writes=2`
while rejecting `reads=3 writes=126`. This preserves compatibility with the
original read-only V960 audit and does not change game execution.

## Authenticated original Windows result

- Previous V970/V975/V981 seven-edge owner evidence remains valid and independently scoped.
- The V993 corrected two-time-call guard passed source-only Linux GCC sanitizer and Windows MSVC tests.
- Authenticated private [V993 run 46274867183](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274867183) **passed** with `exit=zero`, `v960_prefix_valid=1`, `original_shared_time=1`, and `original_helper_return=1`. Its complete terminal is recorded at the beginning of this document.
- Do not interpret that successful return as execution of the fourth SI transfer or as boot verification.

V993 stops after the original completion helper. The separately gated
V975 handler time return and the V981 fourth SI transfer-call frontier
remain later steps. No original main, frontend, frame, world load or
playable game is established by this milestone.

Original Wii binaries, game assets, generated translated code and raw
private compiler traces remain in private runner scratch and are removed
during unconditional cleanup. No proprietary artifacts are uploaded.

## Authenticated double-time diagnosis and successful retry

Original [diagnostic run 46269669993](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46269669993) recorded edge bits 0xf7 and MSR-site bits 0x03. The corrected original-free V990 runtime simulation exercised exactly one earlier nested-time call followed by the shared completion and rejected duplicated earlier calls or repeated MSR sites.

The authenticated [V993 owner rerun 46274867183](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274867183) subsequently passed. This is measured original Windows native execution with strict evidence bounds, not a complete native boot. Its runner retained no proprietary game artifact or generated translated game code in the public repository.
