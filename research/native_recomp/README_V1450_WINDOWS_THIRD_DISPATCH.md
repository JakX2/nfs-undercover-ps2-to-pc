# V1450: default-off Windows third SI dispatcher after original pending RFI

**Windows original-game execution status, 2026-11-29:** Authenticated
[V1400 original SI transfer](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608)
and [V1401 original fifth alarm](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46311753834)
passed. A separate [V1402 owner callback run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46315933376)
is the next authenticated test; all later V1403–V1440 Windows original
results remain required. This source-only integration **does not claim**
V1450 original Windows execution, native boot or gameplay.

## Same-process original code evidence

`windows_success_dispatch_v1450.py` requires the entire strictly
validated original Windows V1400→V1440 predecessor, including the authentic
third held-token RFI, external vector and original trampoline, followed
by one unchanged original `V1158_HELD_DISPATCH` result:
153 guest instruction visits, five original entries, two native PI
reads, ten original instruction polls, held token 3, 38 saved CPU fields.
The result explicitly stops **before the third SI handler instruction**.

An invalid predecessor, duplicate/early/mutated dispatcher marker,
wrong count, unexpected suffix, timeout or failing process is refused.
A verified earlier RFI prefix can remain independently valid on later
dispatcher failure, never turning it into an original dispatcher claim.
The returned status never sets `boot_verified=1`; only bounded public
diagnostics are permitted.

## Private executable continuation (disabled by default)

`prepare_windows_success_dispatch_v1450.py` reuses the already staged
V1440 original Windows RFI installer and the independently authored
V1161 original DOL/ELF, SI dispatcher call-edge and PI device trace
installer. The adapter checks original predecessor headers and exact
private macro composition before installing native labels, with no
guest-code substitution, forced IRQ, fake device acknowledgement or
private data in public source.

`windows_success_dispatch_full_build_v1450.py` composes every earlier
Windows original execution mode and opts in to
`UNDERCOVER_V1158_HELD_DISPATCH`. Its independent
`.github/workflows/wii-v1450-windows-dispatch-owner.yml` runs original-free
source gates on Windows and Linux by default. The native Windows
owner-original job requires a private authorization and explicit
`[v1450-owner-run]` or deliberate authorized workflow dispatch.
Original DOL/ELF, AOT game code and complete private logs are ephemeral;
public failure categories are bounded and temporary inputs are cleaned.

**Do not trigger V1450 owner-original until V1402→V1440 predecessor
owner results have passed independently.** After a genuine third-handler
entry, further IOS/ACK and interrupt-return execution must still
continue into original `OSInit`, `__start`, `main()` and resource/
graphics initialization. None of those milestones is established here.


## Longest authenticated original Windows prefix (read-only)

The owner V1450 full-image driver now emits one `NATIVE_ORIGINAL_PREFIX` result
in addition to its strict terminal verifier. The new
`windows_original_prefix_census.py` uses only existing V1400, V1401, V1402,
V1403, V1420, V1421, V1422, V1430, V1440 and V1450 same-process strict
auditors. Each is applied to the **actual log prefix ending at its exact
authenticated terminal marker**. This prevents a later crash, timeout,
unrecognised service or failed witness from silently erasing an earlier
completed guest-code prefix. Every later step must preserve the strict
predecessor chain; a forged, duplicated or out-of-order marker cannot advance
the certified stage.

The result exposes only a fixed stage enum, an exit category, and whether the
whole log terminated cleanly at that prefix. It never outputs original
addresses, instruction words, symbols, register values, paths or private
raw logs. `boot_verified=0` is unconditional. No original game execution or
run is started by this source-only diagnostic. The original owner V1450 run
continues to require an explicit `[v1450-owner-run]` trigger.
