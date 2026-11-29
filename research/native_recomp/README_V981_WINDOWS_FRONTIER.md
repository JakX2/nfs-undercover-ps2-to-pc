# V981 native Windows second SI transfer-call frontier

**Status, 2026-11-29:** original-free source, auditor, builder and guarded
MSVC integration prepared. **Original Windows V981 execution is not verified.**
This is a bounded stopping point immediately *before* the original next SI
transfer call, not the call's execution, a full game boot or gameplay.

## Native original-code prerequisites

- V926 native Windows original RFI and pending vector were verified earlier.
- V949 original second exception vector/trampoline executed on native Windows.
- V954 original second dispatcher and four OS leaves ran to the handler entry
  in authenticated [run 46244891263](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46244891263),
  with 152 original-native visits and 38 preserved saved-context fields.
- V960 original second SI completion acknowledgement **executed on native
  Windows** in authenticated [run 46247327368](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46247327368).
  The continuous V954 prefix passed and the original handler reached the next
  label after W1C: 48 visits, three reads, one write, 38 saved fields and the
  same held SI token. `boot_verified=0`.
- V970 original Windows post-ACK completion helper **passed** in authenticated
  [run 46255546507](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46255546507)
  at commit `956c898`: 130 native post-ACK visits, 38 preserved saved
  fields and an unchanged exclusive SI token, with `boot_verified=0`.
  Newer runtime guards still need original validation.
- V975 original Windows handler time return **PASSED** in authenticated
  [run 46259897812](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46259897812)
  using commit 5f2c5c7f: its same-process V960/V970/V975 audit had
  exit=zero, 44 original time-helper visits, all three original OS leaves,
  two unchanged MSR writes, 38 saved CPU fields and the exclusive second
  SI token. The next original SI call remains unexecuted; the newer
  phase-local census still requires original-code validation.

## Explicit full-image Windows opt-in

The strict Windows builder chain is:

```text
--owner-scope os-si-handler-time
--owner-native-rfi --owner-native-second-vector
--owner-native-second-dispatch --owner-native-second-ack
--owner-native-post-ack --owner-native-second-time
--owner-native-second-frontier
```

The V981 flag is inactive by default, requires every predecessor and refuses
a synthetic image or progression matrix. It selects
`prepare_windows_second_frontier_v981.py` instead of installing V975 first
and repeating that installation. The existing original-code
`prepare_v975_second_time.install` is invoked with `frontier=True`,
`shared=False`, `success_frontier=False`; its private original DOL/ELF
geometry, translated labels, direct edges, time leaves and native callsite
must all authenticate. No original instruction is replaced with a generated
success marker.

The genuine second-ACK device and original saved CPU frame remain the same
objects across all earlier native stages. At runtime the builder opts in to
`UNDERCOVER_V958_SECOND_ACK=1`, `UNDERCOVER_V967_POST_ACK=1`,
`UNDERCOVER_V975_SECOND_TIME=1` and
`UNDERCOVER_V981_SECOND_FRONTIER=1`. The original fourth call is **not**
performed in this mode.

The read-only `windows_second_frontier_v981.py` auditor requires V975's
strict V926–V970 same-process prefix followed by exactly one original
`V981_TRANSFER_FRONTIER` terminal marker. Its transfer type, idle,
queue-match, callback-known and admission flags are binary. Admission must
equal the conjunction of the first four fields, exactly matching
`SiTransferArguments::admitted()`. It refuses changed, duplicated, reordered,
timed-out or nonzero-exit evidence and always reports
`call_executed=0 boot_verified=0`.

## Source and compiler verification

The updated V975/V981 rejection checks passed in
[source run 46264000402](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46264000402)
(V981) and
[source run 46264000412](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46264000412)
(V975), without starting original execution.

- [V981 audit](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46249741061):
  original-free Windows and Linux source tests passed.
- [V981 preflight](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46249872289):
  original-free Windows and Linux installer-composition tests passed.
- [V981 private owner workflow source gates](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46250333177):
  passed; actual owner-original job correctly skipped without opt-in.
- [V982 MSVC](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46250398881):
  the genuine guarded V958/V975/V981 C++20 header compiled and the earlier
  synthetic ACK/post-ACK witness passed under guest-only and legacy tick
  modes. Neither synthetic execution invokes the original frontier.
- [V982 runtime admission](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46251047319):
  the unmodified V981 `inspect_si_transfer_arguments` template **executed
  natively** under MSVC with synthetic Wii memory: one admitted request and
  four independent refusals for queue mismatch, nonzero big-endian byte,
  absent callback mapping and out-of-range channel in **both** tick modes.
  All original execution flags remained zero.
- [V981 admission truth table](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46251108444):
  source-only Windows and Linux tests covered all 16 binary combinations of
  transfer type, idle controller, queue identity and callback identity;
  admission must equal their conjunction. The original-free audit does not
  pretend that a rejected transfer is a verified call execution.
- [V982 native prerequisite refusals](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46251196943):
  the real V958 C++ `start` returned a refusal without retaining handler
  ownership when V981 was enabled but either V975 time or V967 post-ACK was
  disabled. Guest-only and legacy Windows native builds both passed.
- [V984 complete composed MSVC](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46251514847):
  the pre-existing V984 GCC synthetic second-handler fixture was compiled
  and run under native Windows MSVC x64. Both guest-only and legacy modes
  passed one admitted transfer, two nonadmitted classifications, three
  corrupt-route refusals and a time-only continuation from the original-free
  V958/V975/V981 public C++ source. Every result explicitly reports
  `original_execution=0`.

Reproduce the original-free Python checks:

```text
python3 -m unittest discover -s research/native_recomp -p test_windows_second_frontier_v981.py -v
python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_second_frontier_v981.py -v
python3 -m unittest discover -s research/native_recomp -p test_windows_second_frontier_build_v981.py -v
python3 -m unittest discover -s research/native_recomp -p test_prepare_windows_composed_frontier_v982.py -v
python3 -m unittest discover -s research/native_recomp -p test_windows_owner_gates_v974.py -v
```

## Earlier completion integrity

The V981 opt-in inherits V975's stricter seven-edge V958 completion guard:
the preceding post-ACK helper must first traverse its three original time
OS leaves, producing six matched call entries/returns and two unchanged
MSR writes. Only afterward may the separate V975 time return lead to the
V981 transfer-call frontier. A synthetic early helper return must now be
refused even if a later time result is otherwise structurally valid.
The newer V975 time-return gate also requires one new authenticated visit
to each of its three original OS leaves and to both unchanged MSR-write
sites, relative to a snapshot taken at the *later* handler time call. An
original-free repeated-Restore-MSR/missing-Disable-MSR path must fail with
`kind=10` before the V981 transfer frontier can be reported.
The [V984 native Windows MSVC run 46263206619](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46263206619)
**passed** in both guest-only and legacy modes, including the complete
synthetic V975 to V981 frontier and the new repeated-MSR-site refusals.
The [V958 GCC sanitizer integration run 46263442867](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46263442867)
also **passed**, exercising both composed time paths and the independent
MSR-site census. All of these report `original_execution=0`; actual
original V981 execution and the newer phase-local original-code validation
remain pending. An independently authenticated original V975 Windows run
has now passed using the older runtime; that earlier owner run predates
the new phase-local guard.

## Owner-original execution control

`.github/workflows/wii-v981-windows-original-frontier.yml` is source-only
on ordinary branch pushes. The owner-original job also requires the existing
private-input repository gate and an explicit `[v981-owner-run]` marker on
a research-branch push. Both original Windows V970 and V975 prerequisites have now passed
independent authenticated, same-process audits. The explicit owner-original
V981 attempt is therefore permitted, but must stop before the original
fourth SI call and cannot be called a boot.

Owner-original DOL/ELF, generated translated source and all private compiler
logs stay in runner scratch space. CI reports only bounded public stage
categories, removes private files with unconditional cleanup and uploads no
proprietary artifacts.

Only the original-code run itself, if and when verified, may advance this
milestone. Even then the next SI transfer call, original `main`, frontend,
first frame, world loading and gameplay remain separate execution gates.
