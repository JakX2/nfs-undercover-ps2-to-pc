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

**Do not conflate native synthetic and original instruction counts.** The
compact production-observer synthetic fixture reports four visits and one
write. The separately authenticated original-code V1114 expectation is
**17 visits and 3 writes**. V1420 explicitly rejects the synthetic record,
modified visit/write counts, wrong channel or token, missing prerequisites,
early duplicate/out-of-order markers, appended host chatter, nonzero exits
and true host timeouts.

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
