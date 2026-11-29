# V995 Windows successful-response frontier: original-free audit preparation

**Status, 2026-11-29:** Read-only V995 Windows evidence audit and Linux/Windows
source tests only. No private V995 runner or translated-game-code changes
are enabled. The last confirmed original-game Windows milestone is **V975**
(run 46259897812), pending completion of the independent V981/V993 jobs.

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
one ordered branch, preserved SI token, 38 saved CPU fields and explicit
`call_executed=0 boot_verified=0`. It rejects extra versioned-stage
records, duplicate/forged results, invalid admission flags and timeouts.

## Original-free checks

    python3 -m unittest discover -s research/native_recomp -p test_windows_shared_completion_v993.py -v
    python3 -m unittest discover -s research/native_recomp -p test_windows_success_frontier_v995.py -v

The separate source-only GitHub workflow runs the Python audit and
mutation suites on Ubuntu and Windows. On Linux, it also compiles and
executes the existing original-free V997 C++ SI binding and successful
frontier fixture under GCC AddressSanitizer/UndefinedBehaviorSanitizer.
The workflow has no DOL/ELF access, owner secrets, original-code
translation, private execution, or artifact publication.

This is not a V995 original execution milestone. First native boot,
first frame and playable gameplay remain unverified.
