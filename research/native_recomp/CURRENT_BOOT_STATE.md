# Current native boot state (evidence ledger)

**Last checked:** December 1, 2026 (Poland local date). **Track:** `research/wii-native-recomp-preflight`, draft [PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). **This file is intentionally mutable**; refresh from GitHub Actions before editing or trusting a cached summary. The [stable operating framework](CONTINUOUS_BOOT_FRAMEWORK.md) defines how to interpret it.

## Current authenticated frontier: V1422 original callback suffix PASSED

**Verified December 1, 2026:** [original Windows run #46535337474](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46535337474),
job 142263299997, immutable `b38dfba9318b0996affa012f53df1efcabaea0de`.
Both source gates, authenticated full-image native MSVC build, original
execution, strict audit and cleanup passed. The entire V1421 predecessor
is valid in the same process.

```text
V1422_WINDOWS_SUCCESS_SUFFIX exit=zero v1421_wireless_prefix_valid=1 original_callback_suffix=1 call_executed=0 boot_verified=0
V1123_POSTALARM_SUFFIX ordinal=13 target_class=0 visits=37 writes=0 polls=4 token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0
```

The original 37-visit suffix and four polls are authenticated, with no
writes and all 38 saved fields preserved. This bounded terminal stops
before the next original call. Neither complete callback/handler return,
original main, first frame nor playable startup is verified.

**Next single original action:** request one existing V1430 owner job,
with V1132/V1139/V1145 continuation and unchanged legacy debug-call mode,
paired SRAM fixture, translator pin, guest runtime and strict audits.
Integrate the source-tested installer optimization candidate
`85572fdd35ab584642f8f5e83bb3b06c14f6301f` (Windows/Linux source CI
46539906648; full synthetic installer output differential 46539245251),
including the later third-ACK staging-order correction. The latter is not
active in V1430. Two additional historical SC launch gates are included
and checked by fresh V1430 source prerequisites. Enable redacted timing
for this build; no measured full-build speedup or original equivalence
is claimed until execution passes. Observer transport remains separate.
No duplicate original run or local gameplay test.

## Historical authenticated frontier: V1421 wireless setter/unlock return PASSED

**Verified December 1, 2026 (Poland local date):** [original Windows run
#46525576831](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46525576831),
job 142229224040, immutable `bf896992ff2ad9abb970214b352cb785f44a7d02`.
Both Windows/Ubuntu source gates, authenticated original DOL/ELF,
pinned NWiiRecomp full-image translation, MSVC compilation/link, native
launch and cleanup completed successfully. Strict owner log:

```text
V1421_WINDOWS_SUCCESS_WIRELESS exit=zero v1420_frontier_prefix_valid=1 original_wireless_return=1 token_held=1 boot_verified=0
V1118_POSTALARM_WIRELESS_RETURN original_setter=1 original_unlock=1 changed=0 visits=66 stores=12 token=3 held=1 saved_fields=38 continuation_executed=0 boot_verified=0
```

The corrected paired wireless-zero SRAM fixture and read witness
allow the original unchanged setter/unlock to return. The expected
66 visits and 12 stores are now original-validated, not predictions.
Legacy debug-call mode is retained. The successful revision also
contains source-tested index improvements, so it is not an isolated
one-variable comparison with the failed run. No guest continuation
instruction after the terminal, original main, first frame or gameplay
is yet verified.

Measured wall times (first failed attempt -> successful retry):
startup observer 370.094 -> 333.851s; composed wireless observer
461.163 -> 360.394s; combined native compile/link 752.779 -> 759.793s;
native launch 6.396s (failed) -> 6.374s (passed). Different runner and
source revision; not a controlled benchmark of the optimizations.

**Next single original action:** request one existing V1422 owner job
using its explicit authorization marker, unchanged V1421 runtime
configuration and the existing strict callback suffix audit. Previous
V1422 source gates passed (46525576834), original job was skipped.
Do not start a later owner stage before the actual V1422 result.
The V1422 request additionally promotes only previously tested
historical CI launch restrictions from `32ba97d`; experimental runtime
transport, startup label and wrapper optimizations remain unmerged.
The legacy policy document describes the earlier isolated candidate;
its launch conditions and static tests are now integrated.

## Historical first V1421 owner result: handoff refused before setter entry

[Original Windows run #46509294606](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46509294606)
completed **failure**. All installation, translation and native MSVC
compile/link stages passed; strict original V1420 predecessor is valid.
The native execution stopped at the V1118 wireless handoff with
`route=12 witness=0 stage=7`, before a verified setter return.
This is not a terminal visit/store count mismatch.

Source inspection identifies a likely fixture mismatch: the Windows
builder previously selected patterned nonzero wireless IDs, whereas the
unchanged-setter witness requires the original zero-ID call not to
modify the payload. The existing original-free wireless-zero fixture
clears only those eight bytes. The paired SRAM read observer already
supports `UNDERCOVER_V1224_SRAM_EXPECT=wireless-zero`.
Select both consistently only for the existing V1421+ unchanged-setter
owner modes; retain the earlier patterned/no-SRAM launch defaults.
This is a test-fixture correction, not a shipping save-memory policy or
a proven original execution fix. Do not waive strict predecessor or
wireless return checks.

Measured owner timing: startup observer 370.094s, combined wireless
observer 461.163s, native compile/link 752.779s, native execution 6.396s
(failed). Earlier source-index optimization has not yet been measured
against original inputs. Next: one source-gated original V1421 retry
with the selected fixture, existing debug-call mode and strict audit.
No original main, first frame or playable boot verified.

## Authenticated original V1420 Windows callsite: strict gate PASSED

**Verified November 30, 2026:** [original Windows owner run
#46498342267](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267)
at immutable commit
[`ad5ab897cb703b82faab7c06588f856e94effdeb`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/ad5ab897cb703b82faab7c06588f856e94effdeb)
**completed success**. Both OS source gates and the authenticated original
DOL/ELF passed, as did full original-game translation, staged observers,
MSVC compilation/link, native launch and the full V1403 predecessor
callback/time return. The strict final record was:

```text
V1420_WINDOWS_SUCCESS_FRONTIER exit=zero v1403_time_prefix_valid=1 original_wireless_frontier=1 wireless_call_executed=0 boot_verified=0
V1111_POSTALARM_FRONTIER ordinal=3 visits=23 writes=3 zero_id=1 token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0
V426_WINDOWS_START synthetic=0 verified=1 boot_verified=0
```

This independently **reproduces 23 PPC label visits**, as in original
[#46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335),
and now passes the exact corrected strict auditor. Its C++ visitor checks
the authenticated PPC instruction identity, branch and CPU/memory state.
The separate ordered-index tracker has only synthetic tests; the live
ordered path has not been independently captured. The zero exit is an
intentional callsite stop. **The setter has not executed**, and no game
`main`, frontend, first frame or playable boot is verified.

**Earlier attempts:** [#46479860396](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479860396)
failed before original execution due to premature V1047 staging; fixes
[`850581c`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/850581c9d7fa0a72e9732c50ce843d56819b8603)
and [`49f7385`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/49f7385ec277357dc81657aeec166fbdfd88f590)
corrected order. [#46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335)
reached the original 23-label callback but failed the historic,
unobserved 17-visit expected row. [`02b3608`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/02b3608d52f648d5c42e0607cd21e3007c2d439f)
changed only the exact read-only terminal count; the independent original
rerun above now passed it.

**Observed Windows turnaround from real GitHub Actions stage timestamps:**
74 stages span ~40m57s. Named observer installers together ~25m40s
(1,540 seconds), the **combined** native compilation+link ~11m43s
(703 seconds), and translation ~9 seconds. Longest individual observers:
`success_wireless_frontier_observer` 324s,
`startup_observer` 293s and `wireless_write_observer` 154s.
These are approximate elapsed wall times, not separate compiler/linker
or CPU-time figures. Prioritize reducing repeated full generated-shard
scans with strict semantic/invalidation tests.

**Next authorized original execution:** V1421 wireless setter/unlock
return through the existing private Windows owner workflow, gated on
Windows and Ubuntu source checks. The first request
[run #46506848554](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46506848554)
failed its *Ubuntu original-free timing test*, because the test's mocked
command did not populate `timeout_status['expired']`; the original
owner job was **skipped**. [`adbc63b`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/adbc63b75a9efc921b7581cbc38b3d624b601de2)
corrects only that mock. The next tagged commit requests exactly
**one corrected V1421 owner job**, with unchanged guest code, strict
auditor and verified V1403/V1420 debug-call mode. Default-off timing now
covers all 74 public stage names seen in the original V1420 owner log,
plus the V1421 wireless observer and native launch. **No V1421 original return can be claimed before
its owner job completes.**

## Latest verified original Windows continuation

**Historical V1420 original wireless setter callsite is verified.** Its complete
same-process V1403 OS-time predecessor and callback frontier passed with
23 authenticated PPC visits, three checked stores, zero wireless ID and
held third token. The earlier original
[V1403 native Windows time return
#46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816)
remains a separately authenticated predecessor, not the current frontier.

**Historical target:** V1421 wireless setter and unlock return. This
has since passed with 66 visits and 12 stores, as recorded above.
Current target is V1430 callback/handler return. [Issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41)
tracks the still-unexplained `NWII_TRACE_CALLS` correlation; the
verified debug-call mode is a development diagnostic, not a production fix.

## Most recent authenticated original results

| Claim | Evidence | What it proves / does not prove |
| --- | --- | --- |
| V1420 original Windows callsite **PASSED** | [run 46498342267](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267), pinned `ad5ab897` | Full native translation/link/launch and strict V1403 original predecessor; ordinal-3 wireless callsite 23 visits, 3 stores, held token, `original_wireless_frontier=1`. Intentional stop; setter not executed, no main or boot. |
| V1420 retry (original callsite observed, strict audit refused) | [run 46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335), pinned `a835436e` | All original installer, translator, MSVC and native launch stages passed; the full V1403 prefix is valid and original C++ witness emitted V1111 ordinal 3, 23 visits, 3 stores, held token. Strict old 17-visit audit refused. No setter execution or boot. |
| V1420 attempted owner run (installer refusal) | [run 46479860396](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479860396) | Rejected premature V1047 suffix requirement before newly staged original V1420 callsite execution; **not** a game-code failure at the callsite. |
| Original V1402 callback | [owner-original run 46342388692](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46342388692), immutable `85dbfd400a62e02112493dd85cebdf3e387968c5` | Exact original native Windows callback-prefix witness passed; not original OS-time return, `main` or boot. |
| Original V1403 OS-time (verified) | [owner-original run 46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816), immutable `09131562fb1bd30ee0b81856cb0b2eee2b41a25c` | **Passed strict V1403 post-alarm time return**, V1402 callback and held token. Debug-call launch mode; not `main` or boot. |
| Earlier V1403 no-debug diagnostic (historical) | [owner-original run 46375166083](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46375166083), immutable `c1477bcfb05d7769c4f45f999376c03cfbe8b799` | Failed exact time/callback with trace calls OFF; one same-image callback control passed with debug calls ON. Root cause not established. |
| Three same-executable V1402 controls | [same owner run 46375166083](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46375166083) | All use the exact same linked V1403-compiled PE and private original inputs, with the V1103 runtime time flag removed. One of three passed the strict existing V1402 callback auditor, as detailed below. |
| Compiled predecessor compatibility | [commit 911da351](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/911da351c4ddc3a020b37ad040359e3e3c73bafd), [source CI 46379715286](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46379715286) | Windows and Ubuntu source gates passed, including original-free 80-case shared-hook tests. Not original guest behavior or a new boot milestone. |
| Native scope tracing | [source CI 46374336835](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46374336835) | Both Windows and Ubuntu original-free translation/compile/probe passed. Instrumentation is optional; only owner-original evidence validates actual guest progress. |

**Controlled original V1402 callback results** (private raw logs remain private):

| Control | `NWII_TRACE` | `NWII_TRACE_CALLS` | Strict original V1402 outcome |
| --- | --- | --- | --- |
| Native scope capture + older control flags | `1` | `0` | **FAIL**, `alarm_cardinality` |
| Native scope disabled, debug calls disabled | `0` | `0` | **FAIL**, `alarm_cardinality` |
| Native scope disabled, original V1402 debug calls enabled | `0` | `1` | **PASS**, `verified=1 reason=matched` |

The failing main V1403 and its traced callback control yielded the same bounded native trace summary: **16,678 function entries; 16,695 scope leaves; 20 resumes; zero unknown dispatches; explicit nonzero stop with bounded depth 3**. The native source category for the stop was **`owner_support`** (not the indexed primary V1403 observer), without publishing original symbols, addresses or register contents. `V1403_WINDOWS_TIME_DIAG reason=callback_cardinality` was the main launch's refusal.

### Interpretation, without overclaiming

1. The **debug-call runtime setting** is now a demonstrated difference between strict same-image V1402 outcomes. It is *not yet proven* whether this changes guest control flow, timing, observer behavior or only what a valid trace/auditor receives. The code/auditor and actual trace must be investigated independently before declaring root cause.
2. The **historical failed run 46375166083** used `NWII_TRACE_CALLS=0`; the later authenticated run 46383038816 proved V1403 OS-time with debug-call mode ON. This leaves an instrumentation/host/observer/auditor correlation to isolate, not a need to change guest time arithmetic.
3. The same-image V1402 pass at `NWII_TRACE_CALLS=1` is significant but cannot establish full binary equivalence with the older independent V1402 owner build. The newer PE was compiled with the opt-in scope instrumentation and V1403 observer definitions.
4. The project still has **no verified original `main`, first game frame, frontend, world loading, playable race or full boot**. Do not aggregate unrelated direct-entry bounded execution into an uninterrupted launch.

**Tracked blocker:** [issue #41: `NWII_TRACE_CALLS` changes the strict V1402 callback outcome](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41). Keep this issue, the PR and this status ledger consistent.

## Next single development action

**Run one authenticated original Windows V1430 callback and SI-handler
return.** V1422 passed strictly. The existing V1430 same-process auditor
must authenticate the entire predecessor and all three return witnesses.
Fresh source gates include the optimized installer parity tests and
legacy gate checks. Do not waive any original audit or interpret a
source/installer pass as guest execution. If V1430 succeeds, continue
the existing RFI/vector route; otherwise diagnose the first real refusal.
No local gameplay test is presently needed.

## Parallel work that does not alter faithful owner claims

**Original-free issue #41 preparation:** [commits c1cdf14](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/c1cdf147c5e86ab300990011166dec652733a3b6)
and [9bbe74d](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/9bbe74d604974bfbe54a7fe0c97ef8e589bf41e3)
add `same_image_flag_compare.py`, deterministic synthetic cases, fail-closed
private scratch handling and independent output summaries. The corrected
source-only [Windows/Linux CI 46496181205](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46496181205)
passed. A later change adds a newly compiled original-free C++ subprocess
probe; its own source-only CI must pass before it can be regarded as verified.
No private original run or compile flag was activated by these helpers.
See [comparison contract](SAME_IMAGE_FLAG_COMPARISON.md).


Lane B's [HLE scaffold](../hle_bootstrap/README.md), on [`experiment/hle-bootstrap`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/experiment/hle-bootstrap), is still *candidate-only*. Its first 16 hooks have no verified implementations. Use traces, not a wholesale SDK function count, to decide future low-level leaf implementations. Keep this lane isolated and explicitly report `HLE-assisted` whenever it progresses.

## Evidence update checklist

For every newly verified original result, replace this dated entry with: immutable SHA, workflow run/job, original Windows build/launch status, strict original witness and refusal, exact tracer/diagnostic configuration, scope of what was **not** reached, one minimal next action and current active job. Never include original game code, game-derived translated code, exact original guest addresses, raw private trace/log files or assets in this public ledger.


### V1421 source gate correction and opt-in timing contract

The first source-gated [V1421 request #46506848554](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46506848554) failed an original-free timing test and **never executed the original game**. The test originally mocked `command()` without setting its timeout witness; [`adbc63b`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/adbc63b75a9efc921b7581cbc38b3d624b601de2) corrected the test. The next revision also ensures the timing instrumentation does not access optional timeout metadata at all when disabled, preserving the historical `run_stage()` success contract. The private timing opt-in still reports fixed redacted stage names only, and the original execution/auditor behavior is unchanged.

The latest **single corrected V1421 request** is identified by the newest `[v1421-owner-run]` commit in branch history; inspect its Windows/Ubuntu source gate result before claiming any owner-original game execution. Earlier canceled or failed gated requests must not be mistaken for a wireless setter failure.
