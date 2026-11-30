# Current native boot state (evidence ledger)

**Last checked:** November 30, 2026. **Track:** `research/wii-native-recomp-preflight`, draft [PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). **This file is intentionally mutable**; refresh from GitHub Actions before editing or trusting a cached summary. The [stable operating framework](CONTINUOUS_BOOT_FRAMEWORK.md) defines how to interpret it.

## One authorized original-owner V1420 **retry** in progress

The initial authenticated [V1420 original Windows run #46479860396](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479860396)
**failed before newly staged wireless game-code execution**, at the
`success_wireless_frontier_observer` installer:
`V1420_WINDOWS_SUCCESS_FRONTIER_ROUTE installed=0 reason=windows_v1420_frontier_predecessor`.
Its preflight incorrectly required the V1047 suffix witness before the
nested V1403 installer had produced it. This was an **installer composition
refusal**, not evidence of failed PowerPC execution at the V1420 callsite.

[Correction 850581c](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/850581c9d7fa0a72e9732c50ce843d56819b8603)
preserves exact V1047 identity checking **after** predecessor installation.
[Correction 49f7385](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/49f7385ec277357dc81657aeec166fbdfd88f590)
applies this prerequisite-order fix to V1421/V1422. [Original-free source
guard e346001](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/e346001f19f45d88fc2b91f88df01f3299f82169)
tests the real nested Python preflights and macro validators with staged
synthetic headers. The three source-only audit workflows and owner-source
gates completed **success** on both Windows and Ubuntu, with untagged
owner jobs skipped.

The **single currently authorized original V1420 retry** is
[owner run #46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335),
pinned to [commit a835436e](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/a835436e1dc682544e43489723f570067cf685ad).
Its Windows and Ubuntu source gates, private DOL/ELF authentication and pinned
NWiiRecomp checkout **passed**. At the latest check, the
`owner-original-windows` job was **in progress** inside its combined
translation/link/execution/audit step. **No new V1420 wireless callsite
witness has been verified.** Do not trigger a duplicate original owner run,
infer game execution from the build-stage label, or advance to the setter
until the terminal authenticated result is inspected.

## Latest verified original Windows continuation

**Original V1403 post-alarm OS-time return is verified.** [Authenticated owner run #46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816), pinned commit `09131562fb1bd30ee0b81856cb0b2eee2b41a25c`, completed **success** with `V1403_WINDOWS_SUCCESS_TIME exit=zero v1402_callback_prefix_valid=1 original_time_return=1 token_held=1 boot_verified=0`. It translated and linked the original Wii game to Windows x64 and executed the strict original callback/time witness. It used `NWII_TRACE_CALLS=1`, no C++ scope tracer, and the bounded private trace parser counted zero actual debug-call entries. This result is **not** original `main`, frontend, first frame or a playable race.

**Next original execution target:** the V1420 original wireless-setter callsite, on the same continuous original entry/callback chain. Its active authenticated retry uses V1403's proven `NWII_TRACE_CALLS=1` legacy debug-call runtime mode with strict canonical-trace filtering. It does **not** enable the independent `NWII_CALL_TRACE=1` native scope instrumentation. The flag's root cause remains open in [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41).

## Most recent authenticated original results

| Claim | Evidence | What it proves / does not prove |
| --- | --- | --- |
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

**Inspect the terminal result of the already-running original V1420 retry
#46489677335.** Do not request or schedule another private run while this
job is active.

- If original code reaches the strict wireless-setter callsite, preserve
  that exact authenticated witness, then implement the *next observed*
  original wireless setter/callback hardware interaction rather than
  constructing another unrelated isolated checkpoint.
- If the owner step refuses during staging, isolate the exact preflight or
  generated-code requirement and add a synthetic order regression before
  retrying. If it launches and then fails, use the existing bounded
  diagnostics to distinguish original PPC behavior, native host exits,
  timeouts and observer/auditor mismatch. Do not equate [CALL] entries to
  returns or crash reasons.
- Keep [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41)
  separate from V1420's strict witness. The active retry uses
  `NWII_TRACE_CALLS=1`; it cannot compare that flag with
  `NWII_CALL_TRACE=1` compilation. For a later control, prefer one
  immutable *trace-compiled* PE launched twice with the runtime flag off/on,
  constant game flags and timeout, and distinct private bounded reports.
  This isolates the runtime flag **within the instrumented build**, not
  equivalence to the uninstrumented build.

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
