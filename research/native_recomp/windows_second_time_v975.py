#!/usr/bin/env python3
"""Fail-closed native Windows V975 original second-handler time return audit.

A read-only audit. The original V926, V939, V951, V958 and V967 records
must be one uninterrupted native process prefix, not independent fixtures.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_post_ack_v970 import (
    inspect as inspect_post_ack, diagnostic as post_diagnostic,
    RESULT as POST_RESULT,
)

RESULT=re.compile(
    rb'V975_TIME_RESULT original_time=1 original_leaves=3 '
    rb'unchanged_msr=2 saved_fields=38 token_preserved=1 '
    rb'visits=([1-9][0-9]{0,3}) '
    rb'handler_instruction_executed=0 boot_verified=0'
)
FAULT=re.compile(
    rb'V958_ACK_INVALID kind=(?:[1-9]|10) stage=[0-4] '
    rb'reason=[0-5] call_reason=[0-5] visits=[0-9]{1,4}'
)
# Alternative completion, queue/ABI and later IOS markers cannot be part
# of this seven-edge original V975 result. Check before the V967 prefix as
# well as between that prefix and the V975 terminal.
FOREIGN=(b'V975_',b'V993_',b'V1015_',b'V1021_',b'V1034_',b'V1037_',
         b'V1040_',b'V1240_',b'V1247_')
SCOPED=(b'V960_',b'V970_',b'V975_',b'V981_',b'V989_',b'V967_',b'V958_',b'V951_',b'V939_',
        b'V932_',b'V922_',b'WINDOWS_RFI_CONTEXT_JOIN',*FOREIGN)

def inspect(raw:bytes,rc:int,timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows second time audit input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if POST_RESULT.fullmatch(line)]
    prefix_valid=False
    verified=False
    visits=0
    if len(hits)==1 and not timed_out:
        i=hits[0]
        if not any(row.startswith(FOREIGN) for row in rows[:i+1]):
            _,prefix_valid=inspect_post_ack(b'\n'.join(rows[:i+1])+b'\n',0,False)
            tail=rows[i+1:]
            scoped=[line for line in tail if line.startswith(SCOPED)]
            last=RESULT.fullmatch(scoped[-1]) if scoped else None
            if (rc==0 and prefix_valid and last and
                    scoped==[scoped[-1]] and tail and
                    tail[-1]==scoped[-1] and 1<=int(last[1])<=8192):
                visits=int(last[1])
                verified=True
    exit_reason=('timeout' if timed_out else 'zero' if rc==0 else
                 'exception' if rc<0 or rc>=0xC0000000 else 'other')
    return (
        f'V975_WINDOWS_SECOND_TIME exit={exit_reason} '
        f'v970_prefix_valid={int(prefix_valid)} '
        f'original_time_return={int(verified)} '
        f'original_leaves={3*int(verified)} '
        f'unchanged_msr={2*int(verified)} '
        f'saved_fields={38*int(verified)} token_preserved={int(verified)} '
        f'visits={visits} handler_instruction_executed=0 boot_verified=0',
        verified,
    )

def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        post_diagnostic(line) or bool(RESULT.fullmatch(line)) or
        bool(FAULT.fullmatch(line))
    )
