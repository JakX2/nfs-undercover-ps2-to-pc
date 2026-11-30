# V1420: original-free Windows next wireless-callsite audit

**Verified owner-original boundary, 2026-11-29:** The authenticated
[V1400 Windows original run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608)
passed the genuine third SI transfer return. The
[V1401 original Windows fifth-alarm run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46311753834)
is independently gated and must report its actual result. V1402 callback,
V1403 OS-time and V1420 next wireless callsite are **not established as
original Windows execution** by these source-only tests.

`windows_success_wireless_frontier_v1420.py` is an independently authored,
read-only same-process verifier. It requires the complete validated V1400
successful-response queue/third transfer, V1401 fifth alarm, V1402 callback
prefix and V1403 original OS-time return **before** the exact existing
`audit_v1114_postalarm_frontier.RESULT`. It accepts precisely one final
V1111 original wireless setter *callsite*, not a wireless call return.

**Do not conflate synthetic and original instruction counts.** The
compact production-observer synthetic fixture reports four visits and one
write. The historical V1114 expectation was **17 visits and 3 writes**,
but [its source notes](V1114_POSTALARM_FRONTIER_LAUNCH.md) explicitly did
**not** claim that 17 was observed on the continuous held-third-token
route. The first authenticated [V1420 original Windows execution
#46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335)
instead reported **23 visits, 3 writes, ordinal 3, zero ID and held
token 3**. The C++ witness checks each visited PPC label against the
authenticated 27-label original-code expectation and rejects unexpected
register, memory, branch, tick and code identity. The old 17 was an
overly narrow audit prediction, not a proven held-route limit. The strict
read-only audit now requires **exactly 23**, rejects both 17 and the compact
synthetic 4, and still rejects mismatched writes, channel, token,
order, duplicates, appended host chatter, nonzero exits and timeouts.
Until a new owner-original run finishes with the corrected auditor, record
the callsite as *observed but not yet passed by the strict Windows gate*.

If the later frontier fails, the auditor separately preserves a strictly
validated `v1403_time_prefix_valid=1` if and only if the earlier original
return chain is intact, but reports `original_wireless_frontier=0`.
The marker always sets `wireless_call_executed=0 boot_verified=0`.
A valid callsite is not a wireless setter execution, full game boot, original
`main()`, first frame, menu or gameplay.

The standalone
`.github/workflows/wii-v1420-windows-wireless-frontier-source.yml`
runs mutation tests on Windows and Linux with **no** original-game inputs,
owner work, private code, downloads, game-derived translated code or
artifacts. Future owner-original V1420 execution would require passing
V1401/V1402/V1403 authenticated predecessor runs and a separate verified
private original-code installer.

## Private original-code frontier staging (disabled)

`prepare_windows_success_frontier_v1420.py` is a private **staging-only**
composition for a future native Windows V1420 original callsite. It requires
the preexisting original Windows V831 callback-frontier identity header,
the authentic V1049 register-liveness proof and a successful V1400/V1401/
V1402/V1403 private macro chain. It first installs the independently
authenticated V1403 callback OS-time route and then the original V1113
wireless-frontier observer. V1113 checks the original PPC callback body,
27 instruction labels, two direct call edges, native callback-resume
identity and every existing original-code header, refusing mismatches.

`test_windows_success_frontier_build_v1420.py` and the separate
`wii-v1420-windows-frontier-installer-source.yml` workflow verify ordering,
missing original identity, wrong private macros and bounded refusal on
Windows and Linux without proprietary inputs. **No V1420 owner-original
execution workflow or runtime activation is created by this staging.**
V1401/V1402/V1403 original Windows successors must be proven first.

## Native Windows owner integration staged (default off)

The Windows full-image build now has an independent
`owner_native_success_wireless_frontier` mode. It calls
`prepare_windows_success_frontier_v1420.py` only after the V1403 original
OS-time predecessor, sets `UNDERCOVER_V1111_POSTALARM_FRONTIER=1`, and
passes the same-process log to `windows_success_wireless_frontier_v1420.inspect`.
The private owner gate is
`.github/workflows/wii-v1420-windows-frontier-owner.yml`.
No owner-original V1420 Windows callsite result is claimed by this
staging or its source tests.

## Authenticated original V1403 predecessor and V1420 owner comparison (Nov 30)

[Windows owner-original V1403 run 46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816)
passed the exact V1403 post-alarm OS-time return with the original V1402 callback and held SI token. This was native Windows PE code compiled from the original Wii executable, not a synthetic test. It **did not** reach the V1420 original wireless-setter callsite.

The pre-existing V1420 original Windows owner workflow now offers a
**push-marker-only** `UNDERCOVER_NATIVE_TRACE_SUMMARY=1` setting under
`[v1420-owner-run]`, matching the previously successful debug-call
configuration. The default/manual route still leaves debug-call logging OFF.
The builder's existing exact `trace_calls.audit_view` strips only canonical
preterminal debug entries, while the strict original V1400-V1403 predecessor
and V1420 final callsite witness are unchanged. Any malformed/late call
or altered guest marker still fails. Source tests are not V1420 execution.

This is a controlled diagnostic choice, not a recommended shipping-mode flag.
The earlier no-debug original V1403 refusal versus same-image V1402 callback
success with debug calls enabled remains [issue #41](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues/41).

### One authenticated owner V1420 run request (November 30)

[Windows/Ubuntu V1420 source gates 46479518494](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479518494)
both completed **success** at commit `e3281a3656c02c553e3c4f63d5b9da131b507bc3`.
The original [V1403 native Windows OS-time run 46383038816](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46383038816)
already authenticated the complete callback and time return with debug-call
mode enabled. This **documentation-only** commit requests **one** original
V1420 private Windows owner run via the existing `[v1420-owner-run]` gate,
preserving that debug-call launch condition, the strict original verifier,
and private source/output isolation. The first genuine original wireless
setter callsite result remains unknown until this run completes. No
wireless setter return, original `main`, frontend, first frame or gameplay
is claimed by issuing the request.


## November 30 source-only correction and one V1420 owner retry

**Original V1420 attempt:** [private Windows run #46479860396](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46479860396) did not execute the newly staged wireless
callsite. Its owner job refused at `success_wireless_frontier_observer`:
`windows_v1420_frontier_predecessor`. This was a composition mistake:
V1420 required `wii_third_alarm_suffix_v1047.h` before the nested V1403
installer had created that witness. The earlier **V1403 original OS-time
return remains verified**; neither V1420 nor full game boot is verified.

[Commit 850581c](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/850581c9d7fa0a72e9732c50ce843d56819b8603)
retains pre-existing V831 checks, moves exact V1047 witness validation to
after V1403 installation and passes [Windows/Ubuntu V1420 source audit
#46485745644](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46485745644).
[Commit 49f7385](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/49f7385ec277357dc81657aeec166fbdfd88f590)
applies the same staging correction to the nested V1421/V1422 successors.

[Commit e346001](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/e346001f19f45d88fc2b91f88df01f3299f82169)
adds the synthetic, **original-free** staged contract test
`test_windows_success_staged_dry_run.py`. It calls the actual nested
V1420/V1421/V1422 preflights and macro validators in the Windows owner's
order, while intentionally mocking original-specific DOL/ELF geometry and
translated-code installation. Missing earlier V831/V847 headers, missing/
corrupted late V1047 headers and duplicated private modes must refuse
before a later stage runs. To run it before committing:

```shell
python -m unittest discover -s research/native_recomp -p test_windows_success_staged_dry_run.py -v
```

[Source audits #46489323361](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489323361),
[#46489323399](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489323399) and
[#46489323445](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489323445)
passed Windows and Ubuntu; the V1420/V1421/V1422 owner workflow source
gates [#46489323617](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489323617),
[#46489323470](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489323470) and
[#46489323370](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489323370)
also passed their source jobs, with original owner jobs skipped.

**Owner verification request:** this document update authorizes **one**
V1420 original Windows retry using the existing `[v1420-owner-run]`
push marker. The owner's strictly authenticated private DOL/ELF workflow
will decide whether it reaches the original wireless callsite. It uses
the previously authenticated V1403 debug-call launch configuration,
keeps strict native witness verification, cleans private output and
never uploads proprietary game materials. Do not infer success from the
source-only results or the request itself; avoid duplicate owner runs.


### Authenticated owner V1420 execution result (November 30)

[Original Windows retry #46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335), pinned `a835436e1dc682544e43489723f570067cf685ad`, **passed every installer stage**, translated the original Wii game, compiled and linked the full Windows PE, and executed from the owner launch. The exact V1403 time-prefix verifier passed. The native process exited zero and emitted `V1111_POSTALARM_FRONTIER ordinal=3 visits=23 writes=3 zero_id=1 token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0`. The V1420 verifier rejected this otherwise coherent original witness because it expected the unobserved historical 17 visits. Result: `original_wireless_frontier=0`, `wireless_call_executed=0`, `V1420_WINDOWS_FAILED reason=launch_gate`. `V1403_WINDOWS_TIME_DIAG reason=time_extra` reflects an expected additional frontier row, not a separate OS-time fault. Native code reached the original callsite witness, but the strict V1420 completion gate **did not pass**.

The corrected count is an exact regression-guard change based on the authenticated owner's output and the original-code witness's per-instruction identity checks; **do not** interpret it as arbitrary loosening of the callback's memory safety or an assertion that the wireless setter executed. Recheck source tests on Windows/Linux, then request at most one independently authorized owner-original rerun. No extra original game input, original PC, compiled guest code or raw private log is published here.


### One authenticated post-audit-correction V1420 owner retry (November 30)

The original [V1420 retry #46489677335](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335) compiled and launched and emitted the authentic ordinal-3 frontier witness with **23** visits, **3** checked stores, unchanged held token, and a clean native zero exit. The old 17-visit expected row was not from a held-third-token original run. The strict refusal on that run was an audit metadata mismatch, not an installer failure or demonstrated invalid original PPC execution.

[Correction 02b3608](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/02b3608d52f648d5c42e0607cd21e3007c2d439f) requires exactly the genuinely observed 23 visits, still rejects historical 17, compact synthetic 4, altered writes, ordinal, gate metadata, duplicate records, false original predecessor and nonzero/timeout. The original C++ visitor and guest-code installer are unchanged. The updated original-free source audits [V1420 #46497952357](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952357), [V1421 #46497952526](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952526), [V1422 #46497952521](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952521), and V1420 owner workflow [source gates #46497952401](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46497952401) all passed Windows/Ubuntu; the untagged original owner job was skipped.

**Request exactly one** new authenticated original Windows V1420 verification using the existing `[v1420-owner-run]` workflow gate and proven `NWII_TRACE_CALLS=1` mode. This owner job is required to certify the changed strict auditor against an independently re-executed original image. Do not start a duplicate, publish private game data or interpret an issued run as a passed result. A passed V1420 callsite remains a *callsite stop* with `wireless_call_executed=0 boot_verified=0`, not a setter return, original `main`, frontend, first frame or gameplay.


### Authenticated corrected original V1420 Windows result: PASSED

The single corrected [V1420 original Windows owner run
#46498342267](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46498342267),
pinned to `ad5ab897cb703b82faab7c06588f856e94effdeb`,
**completed success**. It independently reproduced exactly
**23 original callback visits, three checked stores, ordinal 3,
zero ID and held third token**, passing the strict V1403/V1420 auditor:
`original_wireless_frontier=1 wireless_call_executed=0 boot_verified=0`.
It intentionally stopped at the callsite, not after a setter return
or a game boot. Next target is the already staged V1421 original
wireless setter/unlock return, not another V1420 rebuilding loop.
