---
name: Native boot blocker
about: Track the first observed failure in continuous original Wii-to-Windows execution
title: "boot: [observed native operation / strict witness]"
labels: []
assignees: []
---

## Current execution stage

**Lane:** A faithful AOT / B HLE-assisted (choose one, never conflate).
**Target:** original main / first game frame / frontend / world / race.
**Last authenticated continuous original witness:** [run + immutable commit].
**Current failing owner run and immutable SHA:** [links].
**Owner job currently active?** [yes/no; avoid duplicate owner runs].

## First divergence (redacted)

Describe the first **observed** failed native operation or strict witness, not a guessed downstream symptom. Supply only bounded categories/counters and nonproprietary source filenames. State explicitly whether the failure is a host build/refusal, guest operation, observer deliberate exit, timeout or unknown.

## Controlled comparison

| Same original PE and input? | Changed **one** flag/behavior | Strict original result |
| --- | --- | --- |
| yes / no | baseline | ... |
| yes / no | one change | ... |

## Minimal candidate fix

Observed cause or current hypothesis, code seam to change, guest-visible memory/return/interrupt effects required, and why this does **not** fabricate success or replace faithful IOS behavior. If Lane B, list **all** hook overrides and label the result HLE-assisted.

## Verification to run

- [ ] Existing original-free focused tests and negative cases
- [ ] Windows/MSVC and Linux native generated-code checks where applicable
- [ ] No original game code/assets/addresses/traces/artifacts disclosed
- [ ] Exactly one owner-authenticated run after checking current branch and active jobs
- [ ] Update `research/native_recomp/CURRENT_BOOT_STATE.md` and PR #36 with exact proof and nonproof

## Completion criteria

State the first *new authenticated original* event required to close this issue. A green synthetic fixture, successful native PE link or merely triggering a workflow does not close it.

See [working agreement](../../research/native_recomp/CONTINUOUS_BOOT_FRAMEWORK.md).
