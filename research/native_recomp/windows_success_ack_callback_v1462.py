#!/usr/bin/env python3
"""Read-only V1462 original Windows post-third-ACK callback frontier audit.

A validated helper is required in this same native process. The V1182
original-word callback witness permits its precise fixed 71-visit terminal
or canonical 1..256 path-verified terminals. No indirect call executes.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_ack_helper_v1461 import (
    inspect as inspect_helper, diagnostic as helper_diagnostic, HELPER,
)
from audit_v1182_ack_callback import (
    RESULT as CALLBACK, DIAG as CALLBACK_DIAG, REFUSAL as CALLBACK_REFUSAL,
    FAULT as CALLBACK_FAULT, is_result as callback_line_valid,
)

BEFORE_FORBIDDEN=(b'V1180_',b'V1182_',b'V1462_')


def inspect(raw:bytes, rc:int, timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1462 audit input')
    rows=raw.splitlines()
    helper_valid=callback_valid=False
    hits=[i for i,line in enumerate(rows) if line==HELPER]
    if len(hits)==1:
        i=hits[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,helper_valid=inspect_helper(predecessor,0,False)
            callback_valid=(helper_valid and rc==0 and not timed_out and
                            len(rows)==i+2 and callback_line_valid(rows[i+1]))
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1462_WINDOWS_ACK_CALLBACK exit={reason} '
        f'v1461_helper_prefix_valid={int(helper_valid)} '
        f'original_callback_frontier={int(callback_valid)} '
        f'indirect_call_executed=0 boot_verified=0',
        callback_valid,
    )


def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        helper_diagnostic(line) or callback_line_valid(line) or
        re.fullmatch(CALLBACK_DIAG,line) is not None or
        re.fullmatch(CALLBACK_REFUSAL,line) is not None or
        re.fullmatch(CALLBACK_FAULT,line) is not None
    )
