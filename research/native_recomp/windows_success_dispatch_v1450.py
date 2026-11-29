#!/usr/bin/env python3
"""Read-only V1450 Windows original third SI dispatcher-entry audit.

Only an independently authenticated native V1440 same-process third RFI
and vector join may precede the next genuine original dispatcher route.
This source-only audit cannot execute or synthesize original game code.
"""
from __future__ import annotations
import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_rfi_v1440 import (
    inspect as inspect_rfi, diagnostic as rfi_diagnostic, VECTOR,
)
from audit_v1163_held_dispatch import (
    RESULT as DISPATCH, DIAG as DISPATCH_DIAG, FAULT as DISPATCH_FAULT,
)

BEFORE_FORBIDDEN=(b'V1158_',b'V1163_',b'V1450_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1450 audit input')
    rows=raw.splitlines()
    rfi_valid=dispatch_valid=False
    hits=[i for i,line in enumerate(rows) if line==VECTOR]
    if len(hits)==1:
        i=hits[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,rfi_valid=inspect_rfi(predecessor,0,False)
            dispatch_valid=(rfi_valid and rc==0 and not timed_out and
                            rows[i+1:]==[DISPATCH])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1450_WINDOWS_THIRD_DISPATCH exit={reason} '
        f'v1440_rfi_prefix_valid={int(rfi_valid)} '
        f'original_third_dispatcher={int(dispatch_valid)} '
        f'third_handler_instruction_executed=0 boot_verified=0',
        dispatch_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        rfi_diagnostic(line) or line==DISPATCH or
        re.fullmatch(DISPATCH_DIAG,line) is not None or
        re.fullmatch(DISPATCH_FAULT,line) is not None
    )
