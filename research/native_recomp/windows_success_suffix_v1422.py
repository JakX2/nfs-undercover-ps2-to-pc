#!/usr/bin/env python3
"""Read-only V1422 Windows original callback suffix proof after wireless return.

All predecessor and terminal records must belong to one original native
Windows process. A diagnostic is not evidence that a guest instruction ran.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_wireless_return_v1421 import (
    inspect as inspect_wireless, diagnostic as wireless_diagnostic, WIRELESS,
)
from audit_v1127_postalarm_suffix import (
    RESULT as SUFFIX, DIAG as SUFFIX_DIAG, FAULT as SUFFIX_FAULT,
)

BEFORE_FORBIDDEN=(b'V1123_',b'V1127_',b'V1422_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1422 audit input')
    rows=raw.splitlines()
    wireless_valid=suffix_valid=False
    occurrences=[i for i,line in enumerate(rows) if line==WIRELESS]
    if len(occurrences)==1:
        i=occurrences[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            # Authenticate the entire original Windows class-2 queue, third
            # transfer, alarm, callback, OS-time, frontier and wireless return.
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,wireless_valid=inspect_wireless(predecessor,0,False)
            suffix_valid=(wireless_valid and rc==0 and not timed_out and
                          rows[i+1:]==[SUFFIX])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1422_WINDOWS_SUCCESS_SUFFIX exit={reason} '
        f'v1421_wireless_prefix_valid={int(wireless_valid)} '
        f'original_callback_suffix={int(suffix_valid)} '
        f'call_executed=0 boot_verified=0',
        suffix_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        wireless_diagnostic(line) or line==SUFFIX or
        re.fullmatch(SUFFIX_DIAG,line) is not None or
        re.fullmatch(SUFFIX_FAULT,line) is not None
    )
