# Undercover PS2 native Windows port

## Active direction

As of December 1, 2026, the user's primary target is the **PS2 release**, using
[exoteric33/ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp).
This supersedes earlier Wii-first and Carbon-adaptation plans.

- Develop on `research/ps2-native-recomp` from its latest verified state.
- Preserve the Wii branch `research/wii-native-recomp-preflight`, draft PR #36,
  and existing local work. Use Wii and Carbon findings as references when useful.
- Preserve original gameplay, handling, AI, career progression and presentation
  before adding optional improvements.

## Immediate execution goal

Read `research/ps2_executable/NATIVE_RECOMP_BASELINE.md` before repeating work.
It records translation of the original PS2 executable and one compiled unit;
it does not establish a linked runner, boot, first frame or gameplay.

1. Use the original full disc and an unmodified, pinned upstream revision first.
   The recorded baseline pin is `c9a4212e85d2a24226828a8386ebc0ce9cf218df`.
2. Resolve actual build dependencies and attempt the complete native runner.
   Use upstream's existing build, exploration and reporting tools.
3. Capture the first genuine launch result. Fix the demonstrated blocker, then
   proceed toward the first original frame, interactive frontend and driving.
4. Consult the uploaded Hot Pursuit 2 and Most Wanted PS2 reference projects for
   relevant fixes; verify applicability to Undercover before adopting them.

Upstream provides statically translated EE code plus a runtime that emulates
console components and supports interpreter/live-translation paths. Record which
paths are used. Fully AOT-only execution is a later separate gate, not evidence
already supplied by a successful build or an initial compatibility requirement.

## Workflow and evidence

- Favor working code and real game execution. Avoid redundant translation runs,
  synthetic milestones and validation infrastructure that do not unblock work.
- Validate fixes with focused tests and original-game runs where available.
- Distinguish translation, compilation, linking, boot, first frame, frontend and
  gameplay. State what was observed and what remains untested.
- Record exact commands, upstream revision, relevant input hashes and failures.
  A host dependency failure is not a game compatibility failure.
- If execution is blocked, provide reproducible owner-local steps and work on
  independently verifiable improvements without inventing results.
- Commit verified independent source and documentation. Keep original discs,
  executables, extracted assets, generated game code and linked game binaries
  private and outside public commits and public CI artifacts.
- Continue through the existing hourly task when scheduled; do not create a
  duplicate automation or resume Wii-first work from an older instruction.
