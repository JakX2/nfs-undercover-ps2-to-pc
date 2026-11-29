# V995 Windows successful-response frontier: original direct branch verified

**Status, 2026-11-29:** The [V995 owner Windows run 46296218687](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46296218687) **passed** its authenticated native Windows audit. One process reached shared-time return (44 visits), completion-helper return (167), later time-helper return (44), then branch 4 at the direct-transfer frontier (15). The terminal result was `queue_match=0 admitted=0 call_executed=0 boot_verified=0`. The callback branch was not taken; the fourth SI transfer remains unexecuted.

The predecessor V993 successful-response original return **is now verified** in [run 46274867183](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274867183), with original shared-time and helper returns (44/167 visits, 38 preserved fields, two MSR sites, held token). Independently, [V1040 run 46274127615](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274127615) proved an unchanged occupied fourth SI queue slot with only timing-tail mismatch 0xC0, admission class 2, **no executed transfer**. V995's existing branch-4 auditor still uses its distinct legacy four-predicate admission rule; the new original-free regression rejects attempts to convert V1040's read-only class-2 result into a V995 executed/admitted call.

## Native evidence requirements

An opt-in owner-original run must produce one uninterrupted V960
second acknowledgement, V989 completion-local shared-time return, and
V967 helper return. `windows_success_frontier_v995.py` reuses V993's
same-process Windows prefix auditor, then accepts exactly one terminal:

- **Branch 6:** `V995_CALLBACK_FRONTIER` at the original indirect
  callback site. Known identity plus aligned CTR is classified as a
  positive admission, but the callback is not executed.
- **Branch 4:** the original `V975_TIME_RESULT` followed by the
  `V981_TRANSFER_FRONTIER` direct callsite. It reports argument
  admission using V981's four-predicate rule, without executing the call.

The read-only auditor requires zero process exit, bounded visits, exactly
one ordered branch with no intervening host/guest log records, including
the V960 ACK to V989 shared-time to V967 return interval, preserved
SI token, 38 saved CPU fields and explicit
`call_executed=0 boot_verified=0`. It rejects extra versioned-stage
records, duplicate/forged results, invalid admission flags and timeouts.

## Original-free checks

    python3 -m unittest discover -s research/native_recomp -p test_windows_shared_completion_v993.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_success_frontier_v995.py -v

The separate source-only GitHub workflow runs Python audit,
builder-isolation, fixture-staging and mutation suites on Ubuntu and Windows.
On Linux it compiles and executes the original-free V997 C++ SI binding
under GCC AddressSanitizer/UndefinedBehaviorSanitizer; Windows additionally
builds the same synthetic production SI composition using native MSVC x64
in guest-only and legacy modes. It checks both successful branches,
callback-frame and missing-guard refusals, both no-response frontier branches,
and the short no-response callback refusal using the actual SI binding.
The workflow has no DOL/ELF access, owner secrets, original-code
translation, private execution, or artifact publication. The V995
installer additionally stages the exact, publicly authored V796 callback
identity header when it is absent from the private generated runtime
tree; existing mismatched or symlinked headers are refused. On a
failed install or incomplete write, it removes only a header that it
staged itself after closing the file handle.
The owner wrapper is connected only to the independently gated
`wii-v995-windows-original-success.yml` workflow. Its private job
requires `vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'` and an explicit
`[v995-owner-run]` research-branch push marker (or authorized dispatch);
ordinary source-only pushes skip private execution. The gated original [run 46296218687](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46296218687)
completed its strict same-process Windows branch audit successfully.

This verifies the V995 original direct-call boundary, not execution of that
call. First native boot, first frame and playable gameplay remain unverified.

## Earlier time call and V967 handler return

The expanded original-free V997 callback/direct fixture exercises the
earlier authenticated completion-to-nested-time call, then the V989
shared completion time call. After the V989 guard accepts both and all
per-site leaves, the original V967 completion-helper return must also
account for the prior extra four call entries/returns and two original
MSR writes. The former six-entry/two-MSR single-call-only guard refused
the valid synthetic double-time route with kind=9.

The V995 shared-success census now requires 6+4*prior entries and returns,
2+2*prior MSR writes, the exact 0xf3/0xf7 call-edge mask, one shared edge,
the original held frame and one additional visit to every nested OS leaf
and distinct MSR site. Any duplicate earlier edge or missing leaf remains
fail-closed. When V989 shared mode is disabled, the original V970/V975/V981
six-entry, two-MSR and 0x77 mask requirements remain unchanged. This is
original-free research, not a V995 original Windows milestone.

## Successful-response queue ABI census

The next read-only owner mode reuses the verified V995 installer with
`windows_transfer_abi_full_build_v1040.py --successful-response`.
It enables the existing queue history and six-argument diagnostics, but
never enables the third-transfer route. The auditor requires the same
V993 shared-success -> V967 -> V975 -> V981 chain from one process,
plus exactly the queue detail, history and terminal ABI records. It
cannot substitute the independently verified no-response V1040 prefix.
Both modes use the same queue consistency and admission checks.

The separate `wii-windows-success-abi.yml` workflow requires the existing
private-input gate and an explicit `[success-abi-owner-run]` research-branch
push or manual dispatch. Source checks and synthetic native tests precede
an owner run. The V997 fixture covers full-match, timing-tail, core-field
and changed-slot cases on the successful double-time route, in addition
to all existing no-response cases. A successful census will classify this
path only; it will not establish original transfer execution.

## Successful-path owner census request

The source gates passed on Linux and Windows in [run 46300217205](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46300217205). The native synthetic suite also passed in [run 46300216879](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46300216879): GCC ASan/UBSan and native MSVC guest-only/legacy modes, including all four successful-path ABI cases. After those results, the authenticated original [successful-response Windows queue census 46300532619](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46300532619) **passed**. The private translated native Windows executable reached the original direct transfer callsite after the verified V995 shared-success prefix. The unchanged occupied queue slot had a timing-only mismatch mask 192 (0xc0), admission class 2, both time values nonzero, and 293 samples with no queue mutation. Its terminal returned `call_executed=0 boot_verified=0`: the transfer remained disabled in this read-only experiment.

A separate, default-off V1400 successful-response transfer route is documented in [README_V1400_WINDOWS_SUCCESS_THIRD.md](README_V1400_WINDOWS_SUCCESS_THIRD.md). It requires a newly verified original transfer return, rather than treating this class-2 admission as an executed call.
