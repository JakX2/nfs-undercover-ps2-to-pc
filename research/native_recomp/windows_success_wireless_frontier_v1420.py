#!/usr/bin/env python3
"""Read-only V1420 original Windows successful-response wireless call frontier.

Only a complete same-process V1403 original post-alarm OS time return may
precede the original V1114 third callback wireless-setter callsite witness.
This is not wireless execution, full boot, or a request for private inputs.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_time_v1403 import (
    inspect as inspect_time, diagnostic as time_diagnostic, TIME,
)
from audit_v1114_postalarm_frontier import (
    RESULT as FRONTIER, DIAG as FRONTIER_DIAG, FAULT as FRONTIER_FAULT,
)

BEFORE_FORBIDDEN=(b'V1111_',b'V1114_',b'V1420_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1420 audit input')
    rows=raw.splitlines()
    time_valid=frontier_valid=False
    positions=[i for i,line in enumerate(rows) if line==TIME]
    if len(positions)==1:
        i=positions[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            # Authenticate every prior native Windows original return, from
            # class-2 queue admission through transfer/alarm/callback/time.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,time_valid=inspect_time(prefix,0,False)
            # Do not let a failed frontier erase a verified earlier return.
            frontier_valid=(time_valid and rc==0 and not timed_out and
                            rows[i+1:]==[FRONTIER])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1420_WINDOWS_SUCCESS_FRONTIER exit={reason} '
        f'v1403_time_prefix_valid={int(time_valid)} '
        f'original_wireless_frontier={int(frontier_valid)} '
        f'wireless_call_executed=0 boot_verified=0',
        frontier_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        time_diagnostic(line) or line==FRONTIER or
        re.fullmatch(FRONTIER_DIAG,line) is not None or
        re.fullmatch(FRONTIER_FAULT,line) is not None
    )
