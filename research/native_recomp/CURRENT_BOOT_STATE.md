# Current native boot state (evidence ledger)

**Last checked:** November 30, 2026. **Track:** `research/wii-native-recomp-preflight`, draft [PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). **This file is intentionally mutable**; refresh from GitHub Actions before editing or trusting a cached summary. The [stable operating framework](CONTINUOUS_BOOT_FRAMEWORK.md) defines how to interpret it.

## Authenticated original V1420 execution: frontier reached, strict count refused

[Original Windows owner retry #46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335)
at immutable commit
[`a835436e1dc682544e43489723f570067cf685ad`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/a835436e1dc682544e43489723f570067cf685ad)
has **completed with failure**. Both OS source gates and private input
authentication passed. The original-game translator, all legacy and V1420
installer observers, native MSVC configuration, native link and executable
launch **passed**. The original process exited zero, with the full V1403
predecessor witness intact (`v1403_time_prefix_valid=1`).

The original C++ callback frontier witness reached the first wireless
callsite stop and emitted the exact public record:
`V1111_POSTALARM_FRONTIER ordinal=3 visits=23 writes=3 zero_id=1
token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0`.
The **read-only V1420 auditor refused** this as
`original_wireless_frontier=0`, because its historic `audit_v1114`
expectation hardcoded **17 visits**. [V1114's own source notes](V1114_POSTALARM_FRONTIER_LAUNCH.md)
say 17 was an *expectation*, not a verified observation of the held-token
continuation. The C++ witness checks the executed instruction identities,
branch target, memory and register conditions, and held token within the
authenticated 27-label original PPC callback region; the 23 visits
passed those checks. This is **original code beyond V1403**, not a
successful strict V1420 gate, setter execution, `main`, first frame or boot.

The earlier [V1420 original run #46479860396](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479860396)
failed **before** guest execution at an incorrectly premature V1047
preflight requirement; [fixes `850581c`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/850581c9d7fa0a72e9732c50ce843d56819b8603)
and [`49f7385`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/49f7385ec277357dc81657aeec166fbdfd88f590)
resolved that composition error. The second original run reached the
native V1420 witness and exposed the separate stale audit count.

The exact read-only terminal has been corrected to require the
**authentically observed 23** visits, rejecting historical 17 and
synthetic four, without altering the per-PPC-label original C++ witness.
[Source correction `02b3608`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/02b3608d52f648d5c42e0607cd21e3007c2d439f)
passed Windows and Ubuntu V1420/V1421/V1422 source audits
[#46497952357](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952357),
[#46497952526](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952526),
[#46497952521](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952521)
and the existing V1420 owner source gates
[#46497952401](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952401);
the untagged owner job was skipped.

**One corrected original Windows V1420 rerun is now requested** by
[commit `ad5ab897`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/ad5ab897cb703b82faab7c06588f856e94effdeb)
through existing [Actions run #46498342267](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267).
At the latest check its Windows/Ubuntu source gates were queued/in progress.
**No corrected strict owner success may be claimed until its original
Windows execution job completes. Do not start a duplicate rerun.**

## Latest verified original Windows continuation

**Original V1403 post-alarm OS-time return is verified.** [Authenticated owner run #46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816), pinned commit `09131562fb1bd30ee0b81856cb0b2eee2b41a25c`, completed **success** with `V1403_WINDOWS_SUCCESS_TIME exit=zero v1402_callback_prefix_valid=1 original_time_return=1 token_held=1 boot_verified=0`. It translated and linked the original Wii game to Windows x64 and executed the strict original callback/time witness. It used `NWII_TRACE_CALLS=1`, no C++ scope tracer, and the bounded private trace parser counted zero actual debug-call entries. This result is **not** original `main`, frontend, first frame or a playable race.

**Next original execution target:** certify the observed original wireless-setter *callsite* through the corrected V1420 strict auditor, then continue to the genuine setter/callback hardware interaction. The latest owner run used `NWII_TRACE_CALLS=1` legacy debug calls, not the independent `NWII_CALL_TRACE=1` compile-time native tracer. The instrumentation root cause remains open in [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41).

## Most recent authenticated original results

| Claim | Evidence | What it proves / does not prove |
| --- | --- | --- |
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

**Inspect the terminal result of the single requested corrected original
V1420 Windows run #46498342267.** No new original-owner request or
instrumentation is needed while this run is active.

- If the exact V1420 strict gate now accepts the observed original 23-label
  wireless callsite, record the immutable Windows owner result and proceed
  to the *actual* wireless setter/callback hardware interaction. The V1420
  stop explicitly has `wireless_call_executed=0 boot_verified=0`.
- If it still refuses, distinguish installer, compiler, host exit, actual
  PowerPC witness failure, and read-only audit mismatch using the existing
  redacted owner result, before editing code. Retain all original game
  material in private CI scratch and refuse forged witness counts.
- Keep the separate [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41)
  runtime debug-call dependency unresolved. The original-free
  [same-image A/B harness CI
  #46496479045](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46496479045)
  is ready as an optional future comparator, but cannot independently
  prove any original-game behavior until an owner-original test uses it.
  Any divergence in one A/B pair should be reproduced with a second
  pair to exclude run-order or timing noise.

**No local user gameplay test is presently needed.** Current blockers require authenticated original-game CI.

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
