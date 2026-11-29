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
