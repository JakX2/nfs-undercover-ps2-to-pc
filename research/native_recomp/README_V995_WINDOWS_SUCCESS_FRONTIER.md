# V995 Windows successful-response frontier: original-free audit preparation

**Status, 2026-11-29:** Read-only V995 Windows evidence audit, a separate
default-disabled private Windows builder wrapper, and original-free
Linux/Windows source tests. No V995 owner-original execution has been
launched or verified. The last confirmed original-game Windows milestone
is **V981** (run 46264904581), at the original fourth SI callsite with
`queue_match=0 admitted=0 call_executed=0`. The independently attempted
V993 successful-response shared completion (run 46264980078) built and
linked but refused at V989 phase 2; its shared-time return is not verified.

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
ordinary source-only pushes skip private execution. No V995 private
original execution has been requested in this change.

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
