# V993 Windows native shared completion: original-execution candidate

**Status, 2026-11-29:** original-free source, auditor, Windows builder, and
private owner-only CI are staged. **V993 original Windows execution was
attempted but failed the V989 phase-2 guard**, after the full native
Windows executable linked successfully (run 46264980078). The original
V960 acknowledgement passed with 48 visits; the V989 witness reached
four entries, four returns, two MSR writes, held token, then refused
at visit 195 with kind=12. The next diagnostic run will classify
redacted edge/MSR predicate outcomes and bounded internal ordinal masks,
without changing guest execution or exposing guest words or addresses.
The highest verified original Windows milestone is
**V981**, confirmed in authenticated run 46264904581: the full native
Windows image reached the fourth original SI transfer callsite after the
48-visit V960 acknowledgement, 130-visit V970 helper and 44-visit V975
time return. At its 15-visit frontier, type=1, idle=1 and callback_known=1,
but queue_match=0 and admitted=0. The fourth call was **not executed**.
The earlier V975 original milestone was run 46259897812.
V993's eighth-edge shared-time route is a separate **attempted but not
verified** original Windows continuation. Its fail-closed rejection
does not invalidate the independently successful V981 seven-edge route.

## Why a separate eight-edge mode?

The Wii V988 research authenticated a *second* original successful-response
completion call into the already verified system-time helper. The earlier
V970 seven-edge experiment now has independently verified native Windows
post-ACK execution, while V993 is an additional separate candidate.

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

## Next original Windows execution decision

- The older V970 seven-edge original Windows recovery has already passed,
  independently of this successful-path V993 shared-time experiment.
- V993's Linux GCC sanitizer and Windows MSVC original-free checks have
  passed in run 46263442787.
- The gated V993 owner-original run
  [46264980078](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46264980078)
  passed Linux and Windows source gates and entered native Windows
  translate/build/execute. Its original-game outcome remains unverified
  until that job terminates and the private trace passes the strict audit.
- Promote the milestone only if the owner runner builds and launches the
  full original Windows executable and its one-process strict audit reports
  V993_WINDOWS_SHARED exit=zero, v960_prefix_valid=1,
  original_shared_time=1 and original_helper_return=1.

V993 stops after the original completion helper. The separately gated
V975 handler time return and the V981 fourth SI transfer-call frontier
remain later steps. No original main, frontend, frame, world load or
playable game is established by this milestone.

Original Wii binaries, game assets, generated translated code and raw
private compiler traces remain in private runner scratch and are removed
during unconditional cleanup. No proprietary artifacts are uploaded.

## Authenticated two-call retry requested

The [V993 predicate owner run 46269669993](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46269669993)
confirmed that the first-call bit 2 and later shared-call bit 7 were
both observed (0xf7), with the two distinct MSR sites (0x03).
The previously hardcoded 0xf3-only expectation rejected the genuine
earlier time call. The updated original-free V990 runtime simulation
now verifies exactly one earlier complete nested-time call followed
by one later shared call and rejects duplicated earlier calls and
repeated MSR sites. Linux/GCC sanitizer and Windows/MSVC source tests
passed in run 46274736467.

An explicitly tagged V993 owner-original Windows retry is requested
to validate the complete two-call sequence in the full native image.
It must still reach a genuine V989 shared-time result and V967 helper
return in the same original game process. This note is **not** evidence
that original V993 execution already passed. Private originals and
generated source remain confined to runner scratch with cleanup.
