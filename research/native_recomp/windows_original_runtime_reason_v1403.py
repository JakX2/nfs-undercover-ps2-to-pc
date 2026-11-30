#!/usr/bin/env python3
"""Read-only, original-free host dispatcher observations on failed V1403 runs.

Both signatures are public NWiiRecomp output text. They are advisory because
an unknown dispatch can subsequently fall back successfully. Never print
private guest addresses, instruction data, host paths or raw output.
"""
from __future__ import annotations

from windows_startup_scope_v434 import MAX_LOG

UNKNOWN=b'UNKNOWN DISPATCH TO 0x'
NULL_PC=b'[run_game] PC=0 (branch to NULL)'


def observe(raw:bytes)->str:
    if type(raw) is not bytes or len(raw)>MAX_LOG:
        raise ValueError('Windows V1403 host-observation input')
    rows=raw.splitlines()
    unknown=any(row.startswith(UNKNOWN) for row in rows)
    null_pc=any(row.startswith(NULL_PC) for row in rows)
    return ('V1403_WINDOWS_HOST_OBSERVATIONS '
            f'unknown_dispatch_seen={int(unknown)} '
            f'null_pc_seen={int(null_pc)} '
            'boot_verified=0')
