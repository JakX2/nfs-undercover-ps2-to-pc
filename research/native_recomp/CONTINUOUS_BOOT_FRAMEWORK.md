# Continuous native Windows boot framework

**Status:** adopted November 30, 2026. **Authoritative working agreement** for future GPT, Astra, Claude, Codex and human contributions. Read [the current evidence ledger](CURRENT_BOOT_STATE.md) before making a decision. Earlier V-number documents are historical provenance, not the current work queue.

## Objective and definition of success

Port the **Wii/PS2 version of Need for Speed: Undercover** to native Windows x64. Primary method: pinned NWiiRecomp Wii PowerPC **ahead-of-time translation to C++**, linked to a native host runtime. Use Wii as executable source; PS2 as comparative behavior/asset reference and Carbon PC only as a secondary technical fallback.

**The benchmark is continuous control flow:** one original executable, launched once from its genuine entry point, progressing naturally through original `main`, first game-rendered frame, frontend, world loading and a playable race. Do not manually jump into a known guest routine to claim continuous boot. No "80% complete", completion date or new milestone until actual evidence exists.

| Evidence level | May be claimed only when |
| --- | --- |
| Source-only/synthetic | Independently authored fixture and compiler/runtime tests pass. No original-game execution inferred. |
| Original bounded execution | Authenticated original DOL/ELF, pinned build, verified executed instructions and exact witness. Note whether independently entered or continuous. |
| Full-image native build | Original whole translated C++ image links to a native Windows PE; not a successful boot. |
| Original continuous startup | One native process follows original control flow from entry, with verified trace, without manufactured entry jumps or forced success. |
| HLE-assisted startup | Original entry naturally advances with an **explicit list of host-overridden SDK functions**. Never represented as faithful Lane A. |
| Original `main` / first frame / frontend / race | Independently verify each separately. A synthetic triangle, a host splash screen or a callback marker is not a first original game frame. |
| Playable parity | Compare handling, physics, traffic, AI, career progression, saves, graphics, audio and input with the Wii/PS2 release under repeatable tests. |

## Development lanes, without an arbitrary effort quota

**Lane A: faithful AOT/native runtime (default, primary)**

- Use original PPC code for game logic and OS software wherever feasible. Prioritize actual guest behavior and correct CPU state, instruction time/ticks, scheduler/interrupt order, SI/EXI, IPC/IOS/mailbox, MMIO, disc, GX/VI, audio and controller services. Never replace the modeled native IOS mailbox with immediate-return success just to satisfy an observer.
- Diagnose the first invalid call/return, guest instruction, hardware state or native host exit. Implement the observed missing service, not an inventory of speculative SDK APIs.
- New host services must preserve guest-visible memory writes, registers, callbacks, latency, thread and error semantics; check source fixtures and the authentic console behavior. Work to reach `main`, first frame, menu and race in that order.

**Lane B: experimental HLE bootstrap (optional comparison, not a replacement)**

- [Scaffold and candidate batch](../hle_bootstrap/README.md) already exist, with separate branch [`experiment/hle-bootstrap`](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/experiment/hle-bootstrap). Do **not** rewrite or expand this list blindly.
- **Claude-verified mechanism:** pinned NWiiRecomp recognizes built-in symbol-name handlers and explicit `[hle_hooks]` / `hle_hook_name` overrides. Its generator emits a host `void Handler(CPUContext& ctx)`; common PPC argument registers start at `ctx.gpr[3]`, and the generated wrapper returns via `ctx.pc = ctx.lr`. Do not assume a simple synchronous return is sufficient for async IOS calls, callback-driven operations, or guest memory results.
- The private ELF symbol map selects candidate functions, but **real entry/call traces** choose which functions need implementation. The roughly 980 SDK candidates reported during exploration are a **catalogue**, not a work queue. Initial 16 IPC/IOS/EXI/SI/STM/DVD candidates remain **unimplemented** unless individually verified and added to `implemented.txt`. No fake success return or silent zero-fill for missing assets.
- Preserve translated Wii scheduler, context, interrupt masks, queues and threads, and hook only necessary hardware-facing leaves. Keep the two lanes separate. An HLE result includes exact enabled hooks, their tested side effects and a label `HLE-assisted`.
- Treat "80/20" as a **measured experiment**, not a mandatory allocation. Compare independently verified farthest stage reached from the genuine entry plus turnaround cost at a recorded review date, then continue the route that demonstrably advances correct gameplay. Do not merge HLE shortcuts into Lane A without parity proof.

## Operational loop: one observed failure, one minimal correction

1. **Check state and concurrency.** Fetch PR #36, current SHA, owner Actions run and CI status. Confirm no authenticated original run is active before queuing another. Check whether another model committed in the meantime.
2. **Reproduce on one immutable image.** Record pinned NWiiRecomp SHA, owner input identity (private), compiler flags, runtime flags, dispatcher mode and command. Keep images and full traces in owner-private scratch; only public hashes/versions and redacted results are permitted. Separate any build/runner failure from original execution.
3. **Observe before changing.** Use the existing bounded `trace_calls.py` / native `call_trace.h`, their strict public sanitizers and exact startup witness. Count native function enters/leaves, coalesced resumes and unknown dispatches. Distinguish **native C++ scope exit** from an actual PPC `blr`, explicit `_Exit`, OS callback and process crash. Verify interpreter fallback. Find the **first divergence** from the last successful run; a later missing witness is a symptom.
4. **Change one variable.** Compare same PE and inputs with controlled runtime flags; do not combine code, HLE and tracing-mode changes in one experiment. If necessary, separate compile-time tracing from runtime trace enablement, and differentiate debug `[CALL]` logging from private native scope capture.
5. **Fix the responsible operation.** Prefer an independently authored, minimally scoped implementation in the pinned translator or native runtime. Do not inject a synthetic successful guest witness, skip original instructions or exit early to satisfy CI.
6. **Validate in layers.** Test original-free C++/Python fixtures, compile generated PPC on Windows/MSVC and Linux/GCC as relevant, run focused regression/negative cases, then run one authorized original-owner executable. Check strict witness and its negatives; record whether original `main`, frame or race really occurred.
7. **Record and proceed.** Update [CURRENT_BOOT_STATE.md](CURRENT_BOOT_STATE.md) with immutable SHA, owner job/run, real observed boundary, diagnostics, negative scope, next single action and any regression. Add an actionable issue only when helpful. Do not spawn a new V-number workflow or implementation branch for every callsite.

**Fast iteration:** use content-addressed private cache keys that include original input identity, pinned translator/runtime SHA, patch/observer hashes, all C++ compiler definitions and relevant guest/host dispatch configuration. Never reuse compiled objects across different macro/ABI states, publish private generated C++ as an artifact, or treat a cached image as fresh original execution. Prefer independent same-image runtime controls before another complete image rebuild. A future reproducible private cache may be implemented only with isolation, invalidation tests and authorization.

## Live execution frontier (always consult the evidence ledger)

The [current native boot state](CURRENT_BOOT_STATE.md) is authoritative for
**which original owner run has completed**, which run is currently in
progress and which guest operation should execute next. This framework
defines *how* to work; it must not freeze an older "latest" V-number.

[V1403 original Windows OS-time
#46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816)
passed with legacy debug-call mode. The successor
[V1420 original Windows wireless callsite
#46498342267](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267)
**PASSED** the corrected strict audit with 23 PPC label visits,
three checked stores and the original third held SI token.
It stopped intentionally *before* executing the wireless setter,
with `wireless_call_executed=0 boot_verified=0`. The next original
operation is V1421's setter/unlock return; see the ledger for the one
authorized owner run. No original `main`, frontend, game frame or
playable boot has been verified.

**Separate unresolved [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41):**
in the earlier one-PE V1402 comparison, toggling
`NWII_TRACE_CALLS` changed strict callback outcomes. This remains a
runtime/observer/auditor correlation, not an explained original guest
branch difference. The pinned `trace_call` writes buffered `std::cout`
records and an owner `std::_Exit` can skip normal flush; a public trace
summary of zero rows therefore **cannot establish zero trace invocations**.
Keep call-logging as a diagnostic experiment, not a shipping dependency,
and preserve the faithful OS/IOS and callback order.

## Claude handoff: retained facts, caveats and existing work

From the prior Claude investigation (also independently checked against repository source):

- Pinned NWiiRecomp is `595f176f1d24cc54ff2e8389feed12d7fb553cc2`. It **already** supports HLE by name/explicit guest-to-host hook; no new HLE dispatcher architecture is needed. Its built-in handler set is limited; avoid asserting an exact count without inspecting that revision.
- Host hook ABI uses `CPUContext&`, commonly `gpr[3..10]` for inputs, `gpr[3]` for returns and a generated `pc = lr` on return. **Asynchronous semantics still require real state and callbacks.**
- Claude's Lane B scaffold added private hook-table generation, an intentionally empty verified-handler allowlist and 16 candidate first-batch functions. It is experimental; neither the private translation nor guest startup through those 16 handlers was established. See [the existing Lane B files](../hle_bootstrap/README.md). The call-tracing approach was subsequently integrated separately into the faithful branch; **do not recreate** `trace_calls.py`, `apply_call_trace.py`, `call_trace.h` or the already-tested instrumentation.
- Claude correctly called out a 90-KB stacked, compile-time/runtime-gated owner observer header, hard-to-reason-about branches, an underinstrumented original call chain and the risk of endlessly extending micro-checkpoints. Rather than add more wrappers, consolidate trusted observations and advance continuous execution.
- Claude's earlier hypothesis that the V1402 runtime flag might be absent was **not established**. The Windows builder explicitly sets `UNDERCOVER_V1095_AFTER_ALARM=1` in the owner callback mode and the installer sets its compile-time define. A later owner-original V1402 pass proves a real callback execution in that earlier configuration. The new comparison points instead to the debug-call mode difference; see current ledger.
- Claude noted that pinned NWiiRecomp uses a license with commercial restrictions. Treat redistribution and third-party GPL integration as license-review gates, not as permission to bundle engine code.
- Claude's local tracer compilation, synthetic dispatcher harness and offline translator experiments were **not** original-game boot verification. Repo CI is the provenance for committed instrumentation and original-only owner execution.

## Work handoff format

Every development handoff or PR comment should answer, in plain language: **What original guest execution really passed? What did not? What exact SHA/run proves it? What is the first failing native operation and the relevant flag/control comparison? Which minimal code fix and synthetic/owner tests passed? What single next experiment advances the uninterrupted run?** Keep raw traces private.

Cross-references: [current state](CURRENT_BOOT_STATE.md), [existing detailed historical runbook](BOOT_FIRST_RUNBOOK.md), [HLE experiment](../hle_bootstrap/README.md), [toolchain and license cautions](EXTERNAL_WII_TOOLCHAIN_INTEGRATION.md), [PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36).


## Optional private per-stage turnaround measurement (November 30)

Before implementing any private object cache, use the default-off,
independently authored `private_build_timing.py` wall-clock diagnostic.
`UNDERCOVER_PRIVATE_BUILD_TIMING=1` makes the existing private Windows
builder report sanitized `V426_WINDOWS_DURATION` records for
all **74 explicitly allowlisted** named stages observed in the original
V1420 owner log, plus the next V1421 `success_wireless_observer` and
`native_execution`. That includes original-game
translation, every serial observer/patch stage, `native_config` and
the combined `native_build`. Unknown stage strings are rejected so
private symbols or paths cannot become public labels.
Each record includes a bounded integer elapsed time and
`passed|failed|timeout|exception` outcome. The code does not change any
PPC instruction, guest runtime flag, translated file, compiler flag,
execution timeout or build command; the original strict auditors remain
unchanged. The next *separately authorized* V1421 owner job enables this
telemetry. The currently running V1420 original owner job is immutable and
cannot acquire the new measurement retroactively.

**Important limitation:** `native_build` is the CMake/MSBuild invocation
that compiles **and links** `UndercoverWiiLocal`. Its duration is a
combined compile-and-link wall time, **not two independently measured
figures**. The translator's own `translator_build` also combines its
compile and link. Do not invent separate figures. After observing
actual owner timings, instrument MSVC compiler/linker boundaries with
verified private-only output, then investigate a correctly invalidated
cache if compilation is the dominant cost. Avoid storing proprietary
generated code in public or untrusted Actions caches.

## Shared successor-owner runtime condition: V1430–V1462 (source-only)

The original [V1403 time return](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816)
and [V1420 original wireless callsite](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267)
were authenticated with the legacy `NWII_TRACE_CALLS=1` runtime
condition. Its causal influence is still an unresolved research issue,
[issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41).
The first original V1421 wireless setter/unlock-return run
[#46509294606](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46509294606)
passed both source gates and was **in progress** when this preparation
was made. No original setter result is claimed here.

The *existing* six later owner pipelines V1430, V1440, V1450, V1460,
V1461 and V1462 now opt into the same known diagnostic condition
**only** when their own `[v14xx-owner-run]` marker explicitly
authorizes owner-original execution. Normal/manual/source runs remain
trace OFF. There is no new owner workflow or owner run request. A
single original-free `test_successor_trace_launch_parity.py` is run
by the Windows and Ubuntu source gates of each existing pipeline.
It checks exact tag ownership and startup preflight, private gating,
the shared runtime flag and the strict canonical debug-call
normalization. Subsequent original execution still needs individually
authenticated return chains, and `main`/frontend/frames/boot/gameplay
remain unverified. Keep all proprietary game inputs and generated C++
private. Do not equate this preparation with continuous real boot.
