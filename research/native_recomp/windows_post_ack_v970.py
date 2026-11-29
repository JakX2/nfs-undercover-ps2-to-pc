#!/usr/bin/env python3
"""V970 Windows original second ACK successor helper-return audit (read-only).

Require the exact full-image Windows V960 original W1C witness as a prefix.
Do not infer original boot, and do not accept data from a separate process.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_second_ack_v960 import (
    inspect as inspect_ack, diagnostic as ack_diagnostic,
    RESULT as ACK_RESULT,
)

RESULT=re.compile(
    rb'V967_POST_ACK_RESULT original_helper_return=1 saved_fields=38 '
    rb'token_preserved=1 visits=([1-9][0-9]{0,3}) '
    rb'handler_instruction_executed=0 boot_verified=0'
)
FAULT=re.compile(
    rb'V958_ACK_INVALID kind=[1-9] stage=[0-4] reason=[0-5] '
    rb'call_reason=[0-5] visits=[0-9]{1,4}'
)
SEAM=re.compile(
    rb'V970_POST_ACK_SEAM guard=[01] saved_frame=[01] '
    rb'depth=[0-8] visits=[0-9]{1,4} boot_verified=0'
)
PRE_ACK_SCOPED=(b'V967_',b'V960_',b'V970_',b'V975_',b'V981_',b'V989_')
SCOPED=(b'V960_',b'V970_',b'V975_',b'V981_',b'V989_',b'V967_',b'V958_',b'V951_',b'V939_',b'V932_',b'V922_',
        b'WINDOWS_RFI_CONTEXT_JOIN')

def inspect(raw:bytes,rc:int,timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows post ACK audit input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if ACK_RESULT.fullmatch(line)]
    prefix_valid=False
    verified=False
    visits=0
    if len(hits)==1 and not timed_out:
        i=hits[0]
        # Future-phase events and derived audit lines must not precede the ACK.
        if not any(row.startswith(PRE_ACK_SCOPED) for row in rows[:i+1]):
            _,prefix_valid=inspect_ack(b'\n'.join(rows[:i+1])+b'\n',0,False)
            tail=rows[i+1:]
            scoped=[line for line in tail if line.startswith(SCOPED)]
            match=RESULT.fullmatch(scoped[-1]) if scoped else None
            if (rc==0 and prefix_valid and match and scoped==[scoped[-1]]
                    and tail and tail[-1]==scoped[-1] and
                    1<=int(match[1])<=8192):
                visits=int(match[1])
                verified=True
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xC0000000 else 'other')
    return (
        f'V970_WINDOWS_POST_ACK exit={reason} v960_prefix_valid={int(prefix_valid)} '
        f'original_helper_return={int(verified)} saved_fields={38*int(verified)} '
        f'token_preserved={int(verified)} visits={visits} '
        'handler_instruction_executed=0 boot_verified=0',
        verified,
    )

def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        ack_diagnostic(line) or bool(FAULT.fullmatch(line)) or
        bool(RESULT.fullmatch(line)) or bool(SEAM.fullmatch(line))
    )
