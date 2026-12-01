# V1430: default-off Windows original callback and SI-handler return

**Latest authenticated Windows status, 2026-11-29:** Original
[V1400 third SI transfer](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608)
and [V1401 fifth alarm](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46311753834)
passed SHA-verified owner Windows execution. The explicit
[V1402 owner callback run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46315933376)
is an independent prerequisite; V1403, V1420, V1421 and V1422 must
also be authenticated. V1430 is **not an owner-original execution result**.

## One-process proof, no guessed PowerPC instructions

`windows_success_handler_return_v1430.py` requires the entire
V1400→V1401→V1402→V1403→V1420→V1421→V1422 original Windows chain,
then the exact existing V1135, V1143 and V1148 native original witnesses
in order, in **one native Windows process**:

* Original V1132 callback restore/return: 12 visits.
* Original V1139 handler status W1C and ordinal-12 branch: 20 visits,
  one status read, one status write.
* Original V1145 handler GPR restore and dispatcher return: 21 visits,
  15 GPRs restored, SI token 3 still held.

The terminal explicitly states `dispatcher_instruction_executed=0`
and `boot_verified=0`. The auditor refuses duplicate/forged predecessor
events, wrong counts, synthetic-only records, extra output, timeouts,
nonzero process exits and order changes. A valid earlier suffix can
remain a narrow `v1422_suffix_prefix_valid=1` on a later failure,
but cannot turn a failed handler into a success. Diagnostics are bounded.

## Reuse original Linux installers, default off on Windows

`prepare_windows_success_handler_return_v1430.py` composes the already
staged V1422 Windows suffix installer and existing **original-identity**
installers: `prepare_v1134_postalarm_return`,
`prepare_v1141_postalarm_handler`, and
`prepare_v1146_postalarm_handler_return`. Each checks original Wii
DOL/ELF identity, existing generated AOT labels, exact hook/return
geometry and private runtime headers. The adapter verifies private
macro order after each stage. All original game inputs and resulting
translated code remain private.

`windows_success_handler_full_build_v1430.py` sets all earlier
owner-original Windows modes and enables only the three corresponding
V1132/V1139/V1145 continuation flags. The standalone
`.github/workflows/wii-v1430-windows-handler-owner.yml` runs source-only
negative tests on Windows and Linux by default. Its owner-original Windows
job requires an explicit `[v1430-owner-run]` trigger or authorized manual
dispatch, private source authentication, pinned NWiiRecomp, bounded public
diagnostics and unconditional private scratch cleanup.

**This does not execute the dispatcher resume instruction, RFI, original
`OSInit` caller or `main()`**. Those are subsequent boot milestones.
Do not start this owner test before authentic predecessor results and do
not represent its original-free tests as gameplay execution.


## Authorized original V1430 continuation (December 1, 2026)

The strict original V1422 prerequisite has passed in [run 46535337474](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46535337474),
job 142263299997 at `b38dfba9318b0996affa012f53df1efcabaea0de`.
The original suffix stopped before its next call with 37 visits,
0 writes, 4 polls, held token 3, 38 saved fields. Request one existing
V1430 original owner job after fresh Windows/Linux source gates.
The original runtime, compiler, translator, SRAM selection and strict
audits remain unchanged. The source-tested scan/index optimizations
are promoted with whole-tree synthetic differential checks; redacted
timing is enabled. Later ACK staging fix is inactive in this mode.
No V1430 original success or boot is yet claimed.
