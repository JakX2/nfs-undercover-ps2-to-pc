#!/usr/bin/env python3
"""Read-only V1461 Windows original third SI post-ACK helper return.

The same Windows process must first pass the full strict V1460 third-ACK
auditor. A later guest failure cannot be confused with the helper return.
No native guest execution or hardware side effect is performed here.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_ack_v1460 import (
    inspect as inspect_ack, diagnostic as ack_diagnostic, ACK,
)
from audit_v1177_ack_helper import (
    RESULT as HELPER, DIAG as HELPER_DIAG, FAULT as HELPER_FAULT,
)

BEFORE_FORBIDDEN=(b'V1175_', b'V1177_', b'V1461_')


def inspect(raw:bytes, rc:int, timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1461 audit input')
    rows=raw.splitlines()
    ack_valid=helper_valid=False
    hits=[i for i,line in enumerate(rows) if line==ACK]
    if len(hits)==1:
        i=hits[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,ack_valid=inspect_ack(predecessor,0,False)
            helper_valid=(ack_valid and rc==0 and not timed_out and
                          rows[i+1:]==[HELPER])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1461_WINDOWS_ACK_HELPER exit={reason} '
        f'v1460_ack_prefix_valid={int(ack_valid)} '
        f'original_helper_return={int(helper_valid)} '
        f'pi_cleared={int(helper_valid)} boot_verified=0',
        helper_valid,
    )


def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        ack_diagnostic(line) or line==HELPER or
        re.fullmatch(HELPER_DIAG,line) is not None or
        re.fullmatch(HELPER_FAULT,line) is not None
    )
