# Native Windows continuation regression coverage

The combined V1043 synthetic fixture now runs under MSVC and GCC in both
legacy and guest-only dispatch modes. It exercises the production third SI
transfer route, alarm/callback returns, held interrupt re-entry, third ACK,
final RFI, IRQ leaf, IPC initialization, STM and IOS Open. All instruction
words, CPU state and device events in this fixture are synthetic.

## Timing correction

The V438 emitter does not increment the guest instruction counter for a
host dispatcher edge. Inner callback/vector/return witnesses already supported
that policy, but several enclosing third-transfer routes still required a
legacy tick. The combined test exposed this first at the post-alarm callback,
then at vector re-entry and final RFI resume.

The enclosing routes now require the exact selected-policy delta: zero for a
host-only edge in guest-only mode, one in legacy mode. Guest instruction visits
still require one tick. The two-instruction IRQ leaf therefore uses cumulative
offsets 1,2,2,3 in guest-only mode and 2,3,4,5 in legacy mode. SI ownership,
saved CPU state, callback identity, poll order and MMIO checks remain required.
The V1220 diagnostic reports the actual cumulative resume delta (1 or 2).
The existing opposite-policy dispatch-tick negative case remains a refusal
under both modes; additional-tick, missing-label, duplicate-dispatch and state
corruption cases also remain refusals.

## Reproduction

On Linux, run each mode with GCC ASan/UBSan:

```sh
NFS_TEST_GUEST_ONLY_DISPATCH=0 python -m unittest discover -s research/native_recomp -p test_v1043_live_third_handoff.py -v
NFS_TEST_GUEST_ONLY_DISPATCH=1 python -m unittest discover -s research/native_recomp -p test_v1043_live_third_handoff.py -v
```

On Windows the same Python test configures Visual Studio 2022 x64 via CMake.
The dedicated `wii-windows-live-startup-continuation.yml` runs both modes on
Windows and Linux, with no proprietary input or owner execution.

Local Linux: both modes passed. Leak detection was disabled because this
workspace runs under ptrace; address and undefined-behavior sanitizers stayed
enabled. The alarm source regression also passed (3 tests). Cross-platform CI
results: run [46301652951](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46301652951) passed all four Windows/Linux and guest-only/legacy jobs.

## Original execution boundary

[V995 owner 46296218687](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46296218687)
passed the native Windows original successful-response branch and stopped before the
next SI transfer. The [authenticated successful-response ABI census 46300532619](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46300532619)
also **passed**, after genuine V993 shared completion, V967 helper and V975 system-time
returns. Its same-process queue witness recorded mismatch 0xc0 in timing fields only,
an unchanged occupied slot, 293 history samples and admission class 2.
It stopped with `call_executed=0 boot_verified=0`.

The explicitly gated [original Windows V1400 third-transfer run 46304651608](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608)
**passed**: the authenticated original Wii image was translated and linked to
native Windows x64, and the actual third SI transfer executed and returned
with token 3, 105 native guest visits, five matching call entries and returns,
two SI reads, three writes, and all 38 saved CPU fields. The strict same-process
result reported `original_transfer_return=1` and `boot_verified=0`.
The separately gated [V1401 original Windows alarm run 46311753834](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46311753834)
began after V1400 passed and was still in progress at this documentation
checkpoint. A genuine fifth-alarm return, callback, wireless setter, original
`main()`, first frame, frontend and gameplay are **not verified** here. The expanded [four-way native synthetic run 46305512873](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46305512873)
passed both OSes and both dispatch policies, including rejection of missing
V1400 prerequisites and conflicting no-response flags. Independently, the
[original-free V1401 alarm-return source audit 46305875876](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46305875876)
passed Linux and Windows. It verifies only audit logic, not original alarm execution
or a complete Windows boot.

## Successful-response native post-alarm wireless setter return

The original-free successful-response/class-2 SI path now crosses the V1111
next-wireless callsite, then uses the existing production V1118 SRAM
setter/unlock observer. Positive test profiles include unchanged and all-zero
SRAM; negative cases reject changed SRAM, a contrasting nonzero pattern,
original instruction identity, callback entry, saved context, scheduling tick,
device state, poll timing, MMIO store and restored ABI. Every outcome must
retain all five authentic-prior-*fixture* markers in their existing order,
without presenting any of them as verified original Windows game execution.

The older no-response route and its independent V1118 regression matrix remain
untouched. This test does not enable V1420 original owner execution, IOS,
frontend, rendering or game boot.

## Successful-response native post-alarm OS time

The original-free native success-ABI sequence now advances through V1095's
post-alarm callback prefix into the production V1103 OS-time helper and all
three subordinate interrupt/timebase leaves. It verifies the normal
time-return witness and refuses ten independent timing, frame, instruction,
device, offset, poll and return-value mutations. The existing no-response
Linux/Windows modes remain separately tested, and the original Wii callback
and OS time-return remain **unverified** until authenticated owner execution.

## Successful-response native post-alarm callback prefix

The original-free native combined fixture now carries the positive successful
shared-time/class-2 queue branch through its authenticated third SI transfer,
V1048 alarm cancellation, and the actual production V1095 callback prefix
observer. It checks the original-free callback return witness and rejects
mutated indirect instruction, saved context, callback target, poll timing,
stack slot and dispatch tick. The entire previous no-response route remains
a separate regression path. These independently authored synthetic bytes
do **not** establish original Wii Windows callback execution.

## Successful-response third-transfer alarm continuation

The success-branch native fixture now runs **the entire existing V1048 fault
matrix** after its own V1400 success admission: positive alarm return and
fail-closed label mismatch, skipped MMIO write, saved-frame corruption,
missing MMIO read, incorrect MMIO status value and queue mutation. Every
negative must retain its authentic prior SI transfer-return marker, refuse
with bounded V958 alarm fault, and never print a false alarm success.


A second native fixture route now carries the positive V1400 *successful*
shared-completion and timing-tail class-2 queue admission through the existing
third SI transfer and V1048 alarm handoff/return observer. It also checks
alarm-label tampering, saved-context corruption and queue mutation. The old
no-response alarm path and downstream callback/IRQ/IOS Open route remain
independent regression targets. All fixture instruction bytes and device
state are independently authored and **do not** prove original Windows
alarm execution. The dedicated Windows/Linux four-way CI run is the
acceptance gate; no private owner alarm is launched here.

## Follow-up regressions

Four explicit opposite-policy dispatch cases cover callback entry, callback
return, handler return and pending-vector entry. Each must reject the wrong
host tick under both policies, before its next terminal witness.

Broader source CI exposed a composition regression in V1054: the strict V1045
terminal transfer auditor was being given a later V1087 alarm-handoff record.
V1054 now certifies the exact transfer prefix and separately permits either no
handoff or the one exact successful handoff before the alarm. Duplicates,
failed handoffs and unrecognized intervening/trailing activity are refused.
All 31 downstream audit cases pass locally.

The focused owner RFI job in run 46301653041 stopped at harness line 1089,
which still required one host dispatch tick despite compiling guest-only.
The harness now uses the same exact policy as the production witnesses for
both dispatch and resume; its V1136 collector expects the guest-only total.
The corrected [owner run 46302128102](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46302128102)
passed on Linux in both split and nonsplit translation. Its public log contains
24 V1007 second-RFI witnesses and 32 V1130/V1136 third-ACK RFI/resume witness
pairs. Each original RFI records 82 instruction visits and all 38 saved fields;
the third ACK clears PI and reaches a synthetic resume with one cumulative
tick. This confirms focused original execution, not uninterrupted Windows boot.

The follow-up [46302128201](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46302128201)
checks the explicit wrong-policy cases and composed audit tests on both OSes.
The [V958 integration suite](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46302128029)
passed after the alarm composition correction.

V1221 and V1228 now recognize the two exact verified resume records: guest-only
has one cumulative resume tick and legacy has two. No arbitrary tick range is
accepted. The downstream audit tests through IOS Open exercise both records,
reject invalid counts and duplicate/mixed records, and the resume/leaf auditors
require adjacent terminal witnesses with no unexpected trailing activity.
These are source-level evidence checks. Original Windows execution beyond
the now-verified V1400 third SI transfer remains dependent on separately
authenticated owner-original Windows runs, starting with V1401's fifth alarm.

## Fast source syntax preflight

The four-way native Windows/Linux continuation workflow now compiles the
Python test module before expensive C++ admission tests. This prevents a
malformed assertion from wasting native compile cycles and ensures the
owner-original runner is not conflated with a synthetic test-source error.
This preflight does not certify game execution or guest behavior.

## Optional bounded Windows native call trace

The existing NWiiRecomp function-entry logging is parsed by trace_calls.py,
using the private symbol CSV already generated in the owner work directory.
Tracing now defaults **off** for native Windows launches; it is enabled only
by `UNDERCOVER_NATIVE_TRACE_SUMMARY=1` in the host owner run environment.
This avoids unbounded per-call console output and log work in normal original
execution while keeping the explicit V1402 diagnostic route intact.
Set UNDERCOVER_NATIVE_TRACE_SUMMARY=1 for the owner Windows build to add a
sanitized numeric summary and an owner-private head/tail/first-seen report.
The private report remains inside ephemeral scratch and is removed by the
existing unconditional cleanup. No guest code or hardware semantics change.
Linux/Windows source test: python3 -m unittest discover -s research/native_recomp -p test_trace_calls.py -v
Traces have bounded retention (24 head, 24 tail, 128 first-seen functions,
4096 unique entries). A post-alarm entry count is useful for diagnosing
continuation, but zero cannot rule out instructions executed within one
function. Anonymized owner CSV names cannot reliably indicate main() entry.
An exit-zero without an explicit trace stop marker is ambiguous. No
instrumentation result claims complete boot, frame, frontend or gameplay.


## Trace/audit separation

When native function-entry tracing is active, pinned NWiiRecomp emits
[CALL] records to the same private launch log as the original-game
witnesses. The V1402/V1403 auditors require exact witness adjacency.
The owner Windows driver now retains the original full private log for the
bounded trace analyzer but passes an independent audit view that removes
**only complete canonical NWiiRecomp trace-call rows**, with the expected
register fields and aligned guest function PC. Malformed/unknown lines
remain untouched and still invalidate exact-sequence audits. This is a
log-observation correction only, not a bypass of callback, time, return
or hardware gates. The change is verified by original-free unit tests;
a new owner-original run is required for original-code claims.


Terminal guard: the audit view also preserves a valid native [CALL] after
the last non-trace record, rather than silently erasing evidence of guest
execution continuing beyond an observer terminal. The regression checks
both a legitimate pre-witness trace and a post-terminal continuation against
the existing strict V1402 callback auditor.
