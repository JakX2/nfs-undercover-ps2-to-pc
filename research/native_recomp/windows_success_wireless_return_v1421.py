#!/usr/bin/env python3
"""Read-only V1421 successful-response Windows original wireless setter return.

Require an independently authenticated same-process V1420 original wireless
callsite before the original V1121 setter/unlock-return terminal. Never
translate, link, launch or certify a complete native game boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_wireless_frontier_v1420 import (
    inspect as inspect_frontier, diagnostic as frontier_diagnostic, FRONTIER,
)
from audit_v1121_postalarm_wireless import (
    RESULT as WIRELESS, DIAG as WIRELESS_DIAG, FAULT as WIRELESS_FAULT,
)

BEFORE_FORBIDDEN=(b'V1118_',b'V1121_',b'V1421_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1421 audit input')
    rows=raw.splitlines()
    frontier_valid=wireless_valid=False
    occurrences=[i for i,line in enumerate(rows) if line==FRONTIER]
    if len(occurrences)==1:
        i=occurrences[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            # Authenticate V1400 successful queue, transfer, V1401 alarm,
            # V1402 callback, V1403 time and the exact V1420 original callsite.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,frontier_valid=inspect_frontier(prefix,0,False)
            wireless_valid=(frontier_valid and rc==0 and not timed_out and
                            rows[i+1:]==[WIRELESS])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1421_WINDOWS_SUCCESS_WIRELESS exit={reason} '
        f'v1420_frontier_prefix_valid={int(frontier_valid)} '
        f'original_wireless_return={int(wireless_valid)} '
        f'token_held={int(wireless_valid)} boot_verified=0',
        wireless_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        frontier_diagnostic(line) or line==WIRELESS or
        re.fullmatch(WIRELESS_DIAG,line) is not None or
        re.fullmatch(WIRELESS_FAULT,line) is not None
    )
