# V970 native Windows second SI post-ACK nested time leaves

**Status, 2026-11-29:** authenticated Windows full-image V970 **failed**
after independently verified original V960 W1C; a fail-closed, original-free
continuation fix is staged. No original Windows V970, V975 or V981 execution
is claimed until a new completed authenticated run passes its exact audit.

## Original Windows evidence

Authenticated owner-original [run 46249535715](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46249535715)
used the pinned NWii translator and original Wii DOL/ELF. Translation,
private source patching, MSVC compilation and **native Windows x64 PE linking**
all completed successfully. The *same* process repeated the verified V954
second dispatcher and V960 second SI completion acknowledgement:

```text
V426_WINDOWS_LINK linked=1 platform=windows-x64 synthetic=0 boot_verified=0
V958_ACK_RESULT original_w1c=1 next_label=1 saved_fields=38 token_preserved=1 visits=48 reads=3 writes=1 boot_verified=0
V958_ACK_INVALID kind=1 stage=4 reason=0 call_reason=0 visits=57
V970_WINDOWS_POST_ACK exit=other v960_prefix_valid=1 original_helper_return=0 saved_fields=0 token_preserved=0 visits=0 handler_instruction_executed=0 boot_verified=0
```

This failure **does not invalidate V960** and must not be reclassified as
a post-ACK helper return or a game boot. `kind=1` is the V958 pre-instruction
guard/saved-context refusal; the two underlying state-machine witnesses
reported no internal error. That log alone does not distinguish the original
instruction guard from an altered saved CPU frame.

## Private original DOL/ELF provenance, no proprietary bytes

Owner-local, read-only inspection independently compared the private Wii DOL
and ELF instruction words at the affected handler and nested helper sites.
They agree. The original handler calls the completion helper whose W1C is
already verified by V960. The next original completion dependency is the
system-time helper. That helper's original call path invokes three familiar
Wii OS leaves: disable interrupts, read system time, restore interrupts.

From V960's original successor to the first newly encountered OS leaf the
static path has the same bounded number of instruction visits as the
authenticated V970 refusal (visit 57). This **explains the likely guard
mismatch** but is *not proof* the failed process executed that leaf.

The earlier V958 expectation header admitted only the three established
native ACK route edges and lacked these nested time-helper leaf edges.
The existing, independently authenticated
`prepare_v975_second_time.install` verifies and instruments the same three
OS leaves plus the rest of the known bounded call tree, preserving original
branch instructions, native labels, saved integer context and SI token.

The production V958 completion guard first introduced for V970 requires the
completion's full six-entry/six-return call graph and exactly two authenticated
MSR writes before emitting `V967_POST_ACK_RESULT`. A return that skips the
nested time helper is a stage-4 refusal (`kind=9`), not a shortcut to V975 or
successful V970. The same guard now covers the separately gated V975 and
V981 seven-edge modes, so their later handler time return cannot conceal a
skipped completion helper. Existing V970 MSVC/GCC skip-leaves regressions
passed; the expanded V975 skip-leaves test is submitted to CI, not yet
independently validated. This is a read-only witness: no original instruction,
guest return or device state is synthesized or bypassed.

## Minimal V970 correction

The V970 builder now invokes the already-existing original-code V975
time-leaf installer **once** after the authenticated V958 Windows ACK
installation, using `post_ack_helper_leaves_observer` as a separate
source-provenance stage. It admits the bounded seven-edge call-route
configuration required by the original completion's nested time helper.

The native V958 startup gate selects that configuration only if all are true:
`UNDERCOVER_V958_SECOND_ACK=1`,
`UNDERCOVER_V967_POST_ACK=1` and
`UNDERCOVER_V970_POST_HELPER_LEAVES=1`, with
`UNDERCOVER_V975_SECOND_TIME` **disabled**. It refuses incompatible
post-ACK/time combinations and retains the original device and saved-context
checks. There is no injected branch, synthetic return, emulated instruction
or HLE shortcut. The expected terminal remains
`V967_POST_ACK_RESULT original_helper_return=1 ... boot_verified=0`.

**Important distinction:** V970 reuses the authenticated shared OS leaves
because they occur *inside the earlier completion helper*. It does not
execute or validate the separately gated **later original handler time call
(V975)**. The V975 original time-call execution, V981 original SI callsite,
full boot and gameplay remain later milestones.

## Original-free regression coverage

- The [V984 original-free MSVC suite](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46253309098)
  already passed the old ACK/post-ACK/time/frontier scenarios and classified
  two synthetic V970 stage-4 refusal categories in guest-only and legacy mode.
- The [V970 redacted diagnostic source tests](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/9d1435bb0686ee9431d0341b16ade41bd3712ff2)
  reject any diagnostic-only attempt to forge successful original execution.
- New synthetic mode `post-helper-leaves` checks all three real public Wii
  OS leaf witnesses in the nested completion, followed by V967 return
  **without** a V975 time result. The authenticated-free
  [MSVC run 46254867760](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46254867760)
  **passed guest-only and legacy modes**, showing the exact
  `visits=16 later_time=0 original_execution=0` terminal.
- The [extended MSVC run 46255256448](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46255256448)
  **passed** a continuous synthetic route: V970 nested completion return
  followed by a *separate* V975 handler time call and three more shared OS
  leaves, under both dispatch policies, with `original_execution=0`.
- The [V989 shared completion regression](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46254719191)
  also **passed** after preserving the original shared-path `else`
  ownership across the new V970 branch. None of these synthetic passes
  proves actual original Windows V970 execution.
- A [gated owner-original V970 recovery run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46255546507)
  was triggered using commit `956c8988922c8816799765dd815ffe020583936b`.
  It remains unverified until the owner-original Windows job and strict
  same-process terminal audit both succeed.
- The V970 source-gates include the existing exact V975 preflight and its
  shared-leaf composition regression, and owner-side preparation refuses
  duplicated, altered or missing source hooks.

CI owner-private runner scratch retains the only full original executable,
translated game code and compiler logs; cleanup is unconditional and no
game-derived binary or code artifact is uploaded or committed.

## Exact verification gates

1. Original-free Linux/Windows source and native MSVC tests pass, including
   the new nested completion-without-V975 mode.
2. One separately tagged, authenticated owner-original V970 run translates,
   links, and executes the original Windows full PE; its strict chained
   `windows_post_ack_v970.inspect` must report
   `exit=zero v960_prefix_valid=1 original_helper_return=1` and the builder
   `synthetic=0 verified=1 boot_verified=0`.
3. Only after V970 passes can a distinct V975 owner-original Windows run be
   started. V981 remains a later, separately gated original callsite witness.

No stage is promoted solely because a source-only audit or synthetic runtime
test passed.
