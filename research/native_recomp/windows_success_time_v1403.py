#!/usr/bin/env python3
"""Read-only V1403 original Windows successful-response post-alarm OS time audit.

A complete, authentic V1402 callback-prefix return is required in the same
native process. This verifier never loads or translates proprietary game code.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_callback_v1402 import (
    inspect as inspect_callback, diagnostic as callback_diagnostic, CALLBACK,
)
from audit_v1107_postalarm_time import RESULT as TIME, FAULT as TIME_FAULT

BEFORE_FORBIDDEN = (b'V1103_', b'V1107_', b'V1403_')
FAULT = re.compile(TIME_FAULT)


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1403 audit input')
    rows=raw.splitlines()
    callback_valid=time_valid=False
    occurrences=[i for i,line in enumerate(rows) if line==CALLBACK]
    if len(occurrences)==1:
        i=occurrences[0]
        if not any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
            # Authenticate every prior native Windows original function
            # through the V1400 SI transfer, V1401 fifth alarm and V1402
            # indirect callback prefix before accepting the next terminal.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,callback_valid=inspect_callback(prefix,0,False)
            time_valid=(callback_valid and rc==0 and not timed_out and
                        rows[i+1:]==[TIME])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1403_WINDOWS_SUCCESS_TIME exit={reason} '
        f'v1402_callback_prefix_valid={int(callback_valid)} '
        f'original_time_return={int(time_valid)} '
        f'token_held={int(time_valid)} boot_verified=0',
        time_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        callback_diagnostic(line) or line==TIME or FAULT.fullmatch(line) is not None
    )
