#!/usr/bin/env python3
"""Read-only V1440 Windows authentic third held-token RFI/vector join audit.

The entire successful SI queue, callback and handler-return sequence must
precede the original scheduler/loader RFI and third vector in one process.
This module does not load proprietary game files or translate original code.
"""
from __future__ import annotations
import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_handler_return_v1430 import (
    inspect as inspect_handler, diagnostic as handler_diagnostic, HANDLER_RETURN,
)
from audit_v1156_held_epilogue import (
    RFI, RESULT as VECTOR, RFI_DIAG, DIAG as VECTOR_DIAG,
    FAULT as EPILOGUE_FAULT,
)

BEFORE_FORBIDDEN=(b'V1151_',b'V1156_',b'V1440_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1440 audit input')
    rows=raw.splitlines()
    handler_valid=rfi_valid=False
    hits=[i for i,line in enumerate(rows) if line==HANDLER_RETURN]
    if len(hits)==1:
        i=hits[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,handler_valid=inspect_handler(predecessor,0,False)
            rfi_valid=(handler_valid and rc==0 and not timed_out and
                       rows[i+1:]==[RFI,VECTOR])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1440_WINDOWS_THIRD_RFI exit={reason} '
        f'v1430_handler_prefix_valid={int(handler_valid)} '
        f'original_third_rfi={int(rfi_valid)} '
        f'original_vector_join={int(rfi_valid)} '
        f'resumed_instruction_executed=0 boot_verified=0',
        rfi_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        handler_diagnostic(line) or line==RFI or line==VECTOR or
        re.fullmatch(RFI_DIAG,line) is not None or
        re.fullmatch(VECTOR_DIAG,line) is not None or
        re.fullmatch(EPILOGUE_FAULT,line) is not None
    )
