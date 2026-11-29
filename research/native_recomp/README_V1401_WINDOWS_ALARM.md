# V1401: read-only Windows successful SI post-transfer alarm audit

This is an **original-free audit candidate**, not evidence that the game executed the alarm on Windows. The source-only tests prove that a later V1048 alarm-return terminal can be accepted only after the actual V1400 original Windows third-transfer return in the same process, optionally followed by the one exact V1087 handoff.

The owner-original [V1400 run 46304651608](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608) was in progress when this source audit was authored. Its result must be checked before enabling any subsequent game-code path.

The [V1401 original-free source CI 46305875876](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46305875876) **passed** on Windows and Linux. It exercised the exact alarm-return terminal and rejection of altered tokens, call counts, queue history, extra records, timeouts and misordered handoffs. Passing that source-only audit does **not** establish original Windows alarm execution. No V1401 owner execution, complete native Windows boot, frontend or first frame is claimed.

The allowed terminal requires the original low-level V1048 alarm return, held SI token 3, 33 guest visits, three calls, six suffix visits, no timer or lane change and no status read/write. Missing or forged V1028 returns, altered queue history, duplicate records, invalid handoff order, extra host chatter, nonzero exit and timeout are rejected.

This stage deliberately does **not** invoke `prepare_v1048_third_alarm.py`: that installer requires a privately authenticated V786/V789 alarm identity, original-code label coverage and an owner-verified V1400 predecessor, which must be addressed separately.

To run source tests:

```sh
python3 -m unittest discover -s research/native_recomp -p test_windows_success_alarm_v1401.py -v
```

The diagnostic filter also admits only the existing bounded V1048 alarm-fault, V1087 handoff/seam and SI acknowledgment-fault categories. It rejects appended guest addresses, instruction words and other unrecognized fields. These diagnostics do not relax the terminal success audit.

All inputs to this audit are original-free synthetic log fixtures. It does not publish proprietary game assets, function bytes or translated code.

## Original Windows alarm installer (default off)

`prepare_windows_success_alarm_v1401.py` stages a proposed private Windows
alarm successor without enabling original game execution. It reuses V1400's
original DOL/ELF-verified successful SI transfer installer, derives the V786
alarm identity and V789 callback expectation from the **same authenticated
inputs**, and invokes V1048's existing root/label/call-edge validator.

No older V786 native alarm binder is reinstalled over the V958 second-ACK
route. The installer refuses an unexpected or preexisting private header,
requires V1049 liveness proof and V1400 success identity, and cleans the
staged identity when V1048 verification fails. All game-derived material
stays within the private Windows runner.

`test_windows_success_alarm_build_v1401.py` verifies original-free installer
order, exact callback composition, duplicate/tampered identity rejection,
failure cleanup and category-only diagnostic redaction. Source tests alone
never authorize or establish a V1401 owner-original run. Verify V1400 original
transfer return before enabling any new original alarm execution.

## Separate Windows original execution gate (disabled)

The internal `owner_native_success_alarm` flag now selects V1401's
private installer rather than stopping at the V1400 transfer. This lane
requires the V1400 successful-response transfer, V1049 liveness, complete
predecessor startup chain and owner-original-only inputs. It audits
V1400 third-transfer return and V1048 alarm return in the *same process*.

`windows_success_alarm_full_build_v1401.py` and
`.github/workflows/wii-v1401-windows-alarm-owner.yml` constitute an
independent explicit owner gate, with authenticated inputs, SHA-pinned
translator, Windows/Linux source gates, bounded public diagnostics and
unconditional private scratch cleanup. An ordinary push cannot run the
private owner job. Do not trigger it until the existing V1400 owner run
has produced a verified original transfer return. Passing source gates
alone does not prove a Windows alarm or complete boot.
