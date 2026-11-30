# Current native boot state (evidence ledger)

**Last checked:** November 30, 2026. **Track:** `research/wii-native-recomp-preflight`, draft [PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). **This file is intentionally mutable**; refresh from GitHub Actions before editing or trusting a cached summary. The [stable operating framework](CONTINUOUS_BOOT_FRAMEWORK.md) defines how to interpret it.

## One authorized original-owner V1420 run in progress

The **only** requested original V1420 wireless-setter-callsite continuation
is [GitHub Actions run 46479860396](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479860396),
pinned to [commit `5ac265be`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/5ac265be3f106c1b35ad95278996c6115f61cd9f).
It uses the verified V1403 debug-call launch configuration behind the
`[v1420-owner-run]` private-owner gate. Source checks are still running
at this entry; no original V1420 result has been observed. **Do not launch
a duplicate original owner attempt.** Check the completed owner's
strict `V1420_WINDOWS_SUCCESS_FRONTIER` row, the source-gate statuses
and the immutable run SHA before proceeding toward the actual setter.

## Latest verified original Windows continuation

**Original V1403 post-alarm OS-time return is verified.** [Authenticated owner run #46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816), pinned commit `09131562fb1bd30ee0b81856cb0b2eee2b41a25c`, completed **success** with `V1403_WINDOWS_SUCCESS_TIME exit=zero v1402_callback_prefix_valid=1 original_time_return=1 token_held=1 boot_verified=0`. It translated and linked the original Wii game to Windows x64 and executed the strict original callback/time witness. It used `NWII_TRACE_CALLS=1`, no C++ scope tracer, and the bounded private trace parser counted zero actual debug-call entries. This result is **not** original `main`, frontend, first frame or a playable race.

**Next original execution target:** the pre-existing V1420 original wireless-setter callsite, on the same continuous original entry/callback chain. The first owner experiment will use V1403's proven debug-call runtime mode behind the V1420 owner-run marker, with strict canonical-trace filtering. It is an experiment, not a production dependency. The flag's root cause remains open in [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41).

## Most recent authenticated original results

| Claim | Evidence | What it proves / does not prove |
| --- | --- | --- |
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

**Verify the original wireless-setter callsite on an uninterrupted Windows guest launch** using the already-staged original V1420 owner route. Keep [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41) open for the debug flag's root cause.

- Stage a source-tested, **push-marker-only** V1420 owner launch with `UNDERCOVER_NATIVE_TRACE_SUMMARY=1`, reproducing the last successful V1403 debug-call mode. Existing builder applies exact `trace_calls.audit_view` but strict V1420 guest witness remains unchanged.
- Verify with Windows/Ubuntu source CI and mutations that canonical internal debug calls are filtered but malformed and after-terminal calls are never removed. Then request **one** authorized owner-original V1420 run if none is already active. Never publish private binaries, generated code, original symbols or traces.
- On real success or failure, update this ledger with the immutable original run. If it passes, continue to original wireless setter/callback and eventually `main`/real frame, not another speculative micro-checkpoint.
- Do not silently make debug-call logging a faithful production runtime requirement without isolating issue #41.

**No local user gameplay test is presently needed.** Current blockers require authenticated original-game CI.

## Parallel work that does not alter faithful owner claims

Lane B's [HLE scaffold](../hle_bootstrap/README.md), on [`experiment/hle-bootstrap`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/experiment/hle-bootstrap), is still *candidate-only*. Its first 16 hooks have no verified implementations. Use traces, not a wholesale SDK function count, to decide future low-level leaf implementations. Keep this lane isolated and explicitly report `HLE-assisted` whenever it progresses.

## Evidence update checklist

For every newly verified original result, replace this dated entry with: immutable SHA, workflow run/job, original Windows build/launch status, strict original witness and refusal, exact tracer/diagnostic configuration, scope of what was **not** reached, one minimal next action and current active job. Never include original game code, game-derived translated code, exact original guest addresses, raw private trace/log files or assets in this public ledger.
