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
