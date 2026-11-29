#!/usr/bin/env python3
"""Read-only V1430 Windows original callback and SI-handler full return audit.

Requires the same-process original V1400..V1422 prefix, followed by exact
V1132 callback restore, V1139 handler W1C and V1145 handler return witnesses.
All proprietary original-game inputs remain outside this auditor.
"""
from __future__ import annotations
import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_suffix_v1422 import (
    inspect as inspect_suffix, diagnostic as suffix_diagnostic, SUFFIX,
)
from audit_v1135_postalarm_return import (
    RESULT as CALLBACK_RETURN, DIAG as CALLBACK_DIAG, FAULT as CALLBACK_FAULT,
)
from audit_v1143_postalarm_handler import (
    RESULT as HANDLER, DIAG as HANDLER_DIAG, FAULT as HANDLER_FAULT,
)
from audit_v1148_postalarm_handler_return import (
    RESULT as HANDLER_RETURN, DIAG as RETURN_DIAG, FAULT as RETURN_FAULT,
)

BEFORE_FORBIDDEN=(b'V1132_',b'V1135_',b'V1139_',b'V1143_',
                  b'V1145_',b'V1148_',b'V1430_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1430 audit input')
    rows=raw.splitlines()
    suffix_valid=handler_valid=False
    hits=[i for i,line in enumerate(rows) if line==SUFFIX]
    if len(hits)==1:
        i=hits[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,suffix_valid=inspect_suffix(predecessor,0,False)
            handler_valid=(suffix_valid and rc==0 and not timed_out and
                           rows[i+1:]==[CALLBACK_RETURN,HANDLER,HANDLER_RETURN])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1430_WINDOWS_HANDLER_RETURN exit={reason} '
        f'v1422_suffix_prefix_valid={int(suffix_valid)} '
        f'original_callback_return={int(handler_valid)} '
        f'original_si_handler_return={int(handler_valid)} '
        f'dispatcher_instruction_executed=0 boot_verified=0',
        handler_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        suffix_diagnostic(line) or line in (CALLBACK_RETURN,HANDLER,HANDLER_RETURN) or
        any(re.fullmatch(pattern,line) is not None for pattern in (
            CALLBACK_DIAG,CALLBACK_FAULT,HANDLER_DIAG,HANDLER_FAULT,
            RETURN_DIAG,RETURN_FAULT
        ))
    )
