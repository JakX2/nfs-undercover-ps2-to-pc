# V1401: read-only Windows successful SI post-transfer alarm audit

This is an **original-free audit candidate**, not evidence that the game executed the alarm on Windows. The source-only tests prove that a later V1048 alarm-return terminal can be accepted only after the actual V1400 original Windows third-transfer return and the one exact positive V1087 handoff in the same process.

The owner-original [V1400 run 46304651608](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46304651608) **passed** with the authentic original Windows successful-response third SI transfer return (105 visits, five matching entries/returns, two reads, three writes, token 3, 38 saved fields). That result authorizes a separately gated V1401 alarm experiment, but does not prove that the original alarm has executed.

The [V1401 original-free source CI 46305875876](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46305875876) **passed** on Windows and Linux. It exercised the exact alarm-return terminal and rejection of altered tokens, call counts, queue history, extra records, timeouts and misordered handoffs. Passing that source-only audit does **not** establish original Windows alarm execution. No V1401 owner execution, complete native Windows boot, frontend or first frame is claimed.

The allowed terminal requires **exactly one successful V1087 alarm handoff immediately after V1400's genuine transfer return**, then the original low-level V1048 alarm return, held SI token 3, 33 guest visits, three calls, six suffix visits, no timer or lane change and no status read/write. An alarm terminal without its actual handoff is never admitted. Missing or forged V1028 returns, altered queue history, duplicate records, invalid handoff order, extra host chatter, nonzero exit and timeout are rejected.

The original read-only V1401 audit alone did **not** invoke `prepare_v1048_third_alarm.py`. The later **separately gated** V1401 owner build now reuses the already staged V786/V789 original-code alarm identity, verifies that private header exactly against the authenticated DOL/ELF, and then invokes the existing V1048 alarm installer. It remains default off without an explicit authenticated owner run.

To run source tests:

```sh
python3 -m unittest discover -s research/native_recomp -p test_windows_success_alarm_v1401.py -v
```

The diagnostic filter also admits only the existing bounded V1048 alarm-fault, V1087 handoff/seam and SI acknowledgment-fault categories. It rejects appended guest addresses, instruction words and other unrecognized fields. These diagnostics do not relax the terminal success audit.

All inputs to this audit are original-free synthetic log fixtures. It does not publish proprietary game assets, function bytes or translated code.

## Independent original transfer prefix evidence

The read-only V1401 auditor now certifies a same-process original V1400
transfer-return **prefix separately** from the later alarm completion.
A malformed alarm, unexpected suffix, timeout or failing process can leave
`v1400_prefix_valid=1` while `original_alarm_return=0` and the owner
launch gate fails. This reports only the narrower verified original-code
execution. Duplicated or forged transfer records, altered original queue
history and unauthenticated predecessors still force prefix=0.
No failure case can assert an original alarm return, complete boot or
successful owner run.

## Original Windows alarm identity reuse (default off)

The existing original Windows handler-return precursor installs the privately
authenticated V786 cancel-alarm header and augments it with V789's original
callback identity. V1401 must reuse this same header, not create another or
reinstall an overlapping V786 observer. The private
`prepare_windows_success_alarm_v1401.py` adapter composes V1400's genuine
successful-response transfer, verifies the existing V786/V789 header byte for
byte against the same original DOL/ELF, then invokes V1048's existing
native-label, call-edge and alarm-suffix installer.

The adapter fails closed on a missing, symlinked, oversized or tampered private
header, absence of the V1400 macro or V1049 liveness proof, and invalid
original-code geometry. A failed V1048 preflight leaves the preexisting
V786/V789 header untouched. All derived material remains private.

`test_windows_success_alarm_build_v1401.py` checks source-only predecessor
order, exact identity reuse, no duplication, failure preservation, and public
diagnostic redaction. Source tests cannot establish original Windows alarm
execution.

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
private owner job. The authenticated V1400 owner run **has passed** (2026-11-29), satisfying
the transfer-return prerequisite for one explicitly gated V1401 original Windows
alarm attempt. Passing V1401 source gates alone cannot establish that the
original alarm returned, or that the game completed boot.

## First owner-original alarm experiment

V1400's genuine Windows third-transfer return is independently verified. An
explicit `[v1401-owner-run]` change launches exactly one V1401 authenticated
Windows original-image test. The test stops at the original fifth alarm
return (if reached); it cannot establish a full game boot. Its actual run
ID, outcome and bounded public markers must be recorded before extending
this original-code boundary. Do not copy private translated game code,
DOL/ELF images, or unfiltered guest traces into PR comments or artifacts.
