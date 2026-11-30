#!/usr/bin/env python3
"""Read-only V1460 original Windows third SI completion ACK terminal.

Require a genuinely reauthenticated V1450 original dispatcher in this same
native process. The existing V1171 witness supplies the exact ACK terminal.
This module does not run code, acknowledge hardware or establish boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_dispatch_v1450 import (
    inspect as inspect_dispatch, diagnostic as dispatch_diagnostic, DISPATCH,
)
from audit_v1171_third_ack import (
    RESULT as ACK, DIAG as ACK_DIAG, FAULT as ACK_FAULT,
)

BEFORE_FORBIDDEN=(b'V1167_',b'V1171_',b'V1460_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1460 audit input')
    rows=raw.splitlines()
    dispatcher_valid=ack_valid=False
    hits=[i for i,line in enumerate(rows) if line==DISPATCH]
    if len(hits)==1:
        i=hits[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            predecessor=b'\n'.join(rows[:i+1])+b'\n'
            _,dispatcher_valid=inspect_dispatch(predecessor,0,False)
            ack_valid=(dispatcher_valid and rc==0 and not timed_out and
                       rows[i+1:]==[ACK])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1460_WINDOWS_THIRD_ACK exit={reason} '
        f'v1450_dispatch_prefix_valid={int(dispatcher_valid)} '
        f'original_third_ack={int(ack_valid)} '
        f'pi_cleared={int(ack_valid)} boot_verified=0',
        ack_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        dispatch_diagnostic(line) or line==ACK or
        re.fullmatch(ACK_DIAG,line) is not None or
        re.fullmatch(ACK_FAULT,line) is not None
    )
