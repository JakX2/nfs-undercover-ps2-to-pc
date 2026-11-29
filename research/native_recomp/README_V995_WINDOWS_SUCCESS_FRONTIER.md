# V995 Windows successful-response frontier: original owner test in progress

**Status, 2026-11-29:** The separate [V995 owner Windows run 46296218687](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46296218687) passed Linux and Windows source gates and entered authenticated native Windows translation/link/execution. Its owner-original Windows job was still in progress at the last verification; **no V995 original branch outcome is promoted**.

The predecessor V993 successful-response original return **is now verified** in [run 46274867183](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274867183), with original shared-time and helper returns (44/167 visits, 38 preserved fields, two MSR sites, held token). Independently, [V1040 run 46274127615](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46274127615) proved an unchanged occupied fourth SI queue slot with only timing-tail mismatch 0xC0, admission class 2, **no executed transfer**. V995's existing branch-4 auditor still uses its distinct legacy four-predicate admission rule; the new original-free regression rejects attempts to convert V1040's read-only class-2 result into a V995 executed/admitted call.

## Future native evidence requirements

A future opt-in owner-original run must produce one uninterrupted V960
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
was explicitly requested and is not considered verified until its strict
same-process Windows branch audit completes.

This is not a V995 original execution milestone. First native boot,
first frame and playable gameplay remain unverified.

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
