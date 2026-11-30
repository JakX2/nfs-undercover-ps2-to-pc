# Current native boot state (evidence ledger)

**Last checked:** November 30, 2026. **Track:** `research/wii-native-recomp-preflight`, draft [PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). **This file is intentionally mutable**; refresh from GitHub Actions before editing or trusting a cached summary. The [stable operating framework](CONTINUOUS_BOOT_FRAMEWORK.md) defines how to interpret it.

## In-flight original owner experiment (check before requesting another)

**One** original V1403 reproduction has been admitted by
[commit `09131562`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/09131562fb1bd30ee0b81856cb0b2eee2b41a25c)
using the already successful V1402 runtime debug-call option:
[owner workflow run 46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816).
The prior [source-gate run 46382754014](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46382754014)
passed **Windows and Ubuntu** for the [new launch-mode tests `20e759a6`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/20e759a6e6192d179fb1026f841db4b6b48cac91).
The tagged run's own Windows and Ubuntu source gates also passed;
private owner job `141727980620` is currently executing its
original Windows translation/link/strict OS-time audit at the time of this
entry. **Do not queue a duplicate**; check its terminal result and sanitized
`V1403_WINDOWS_SUCCESS_TIME` before advancing.

The independently successful [original V1402 job 46342388692](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46342388692)
had `NATIVE_CALL_TRACE entries=0` even with `NWII_TRACE_CALLS=1`.
Pinned NWiiRecomp's debug-call boolean guards function-entry logging;
an observable flag dependency need not involve any actual printed calls.
Its default guest timebase advances by instruction count unless
`NWII_WALLTB` is enabled. Thus neither `std::cout` formatting effects nor
wallclock timing is a confirmed root cause. Treat those as hypotheses,
not explanations or a reason to alter faithful runtime semantics.

## Most recent authenticated original results

| Claim | Evidence | What it proves / does not prove |
| --- | --- | --- |
| Original V1402 callback | [owner-original run 46342388692](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46342388692), immutable `85dbfd400a62e02112493dd85cebdf3e387968c5` | Exact original native Windows callback-prefix witness passed; not original OS-time return, `main` or boot. |
| Original V1403 OS-time | [owner-original run 46375166083](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46375166083), immutable `c1477bcfb05d7769c4f45f999376c03cfbe8b799` | **Failed strict V1403**. Full original DOL/ELF translation, PE linking and launch occurred, but no accepted original OS-time terminal or V1402 callback in its *primary* V1403 launch. |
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
2. The main V1403 launch has `NWII_TRACE_CALLS=0`; thus no result on V1403 OS-time behavior can be inferred while its callback prerequisite fails. **Do not patch OS-time arithmetic on speculation.**
3. The same-image V1402 pass at `NWII_TRACE_CALLS=1` is significant but cannot establish full binary equivalence with the older independent V1402 owner build. The newer PE was compiled with the opt-in scope instrumentation and V1403 observer definitions.
4. The project still has **no verified original `main`, first game frame, frontend, world loading, playable race or full boot**. Do not aggregate unrelated direct-entry bounded execution into an uninterrupted launch.

**Tracked blocker:** [issue #41: `NWII_TRACE_CALLS` changes the strict V1402 callback outcome](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41). Keep this issue, the PR and this status ledger consistent.

## Next single development action

**First collect the terminal result of the already-running authenticated V1403 debug-call experiment; then investigate and remove any accidental dependence on `NWII_TRACE_CALLS=1` before claiming stable continuous startup.**

- Inspect the pinned NWiiRecomp `g_trace_calls` initialization and `trace_call` injection, the host launch flags and the exact callback auditor. Check whether debug calls alter instruction timing, guest scheduling, native host output/event order or verification filtering. Use public original-free reproductions first.
- Record a strict same-image binary/control matrix that changes only one runtime flag per launch. Do not compare compiled binaries with different observer definitions as if runtime-identical.
- The **single** authorized debug-call-mode original V1403 run is already in progress above. Do not start another. On completion, inspect its exact original time terminal, callback-prefix status and public refusal reasons before deciding the next operation; do not enable HLE or force successful return.
- Independently review whether the 90-KB observer header can be simplified without changing behavior. Do **not** launch a massive rewrite during this blocking investigation.
- Recheck [workflow 46375166083](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46375166083) and current branch HEAD before the next commit; do not start a duplicate original-owner job.

**No local user gameplay test is presently needed.** The current blocker is a private original execution/verification difference.

## Parallel work that does not alter faithful owner claims

Lane B's [HLE scaffold](../hle_bootstrap/README.md), on [`experiment/hle-bootstrap`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/experiment/hle-bootstrap), is still *candidate-only*. Its first 16 hooks have no verified implementations. Use traces, not a wholesale SDK function count, to decide future low-level leaf implementations. Keep this lane isolated and explicitly report `HLE-assisted` whenever it progresses.

## Evidence update checklist

For every newly verified original result, replace this dated entry with: immutable SHA, workflow run/job, original Windows build/launch status, strict original witness and refusal, exact tracer/diagnostic configuration, scope of what was **not** reached, one minimal next action and current active job. Never include original game code, game-derived translated code, exact original guest addresses, raw private trace/log files or assets in this public ledger.
