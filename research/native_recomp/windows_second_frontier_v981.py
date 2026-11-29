#!/usr/bin/env python3
"""Read-only Windows V981 original second SI transfer-call frontier audit.

Only an uninterrupted, successful V975 original time-helper prefix in the
same process can admit this diagnostic. The next original call remains
unexecuted. Source tests are original-free and cannot certify boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_second_time_v975 import (
    inspect as inspect_time, diagnostic as time_diagnostic,
    RESULT as TIME_RESULT,
)

RESULT=re.compile(
    rb'V981_TRANSFER_FRONTIER type=([01]) idle=([01]) '
    rb'queue_match=([01]) callback_known=([01]) admitted=([01]) '
    rb'visits=([1-9][0-9]{0,3}) token_preserved=1 saved_fields=38 '
    rb'call_executed=0 boot_verified=0'
)
FAULT=re.compile(
    rb'V958_ACK_INVALID kind=11 stage=[0-5] reason=[0-5] '
    rb'call_reason=[0-5] visits=[0-9]{1,4}'
)
# Refuse later-phase/alternate-branch traces before the V975 prefix,
# and do not silently discard them before the fourth original SI call.
FOREIGN=(b'V981_',b'V993_',b'V1015_',b'V1021_',b'V1034_',b'V1037_',
         b'V1040_',b'V1240_',b'V1247_')
SCOPED=(b'V960_',b'V970_',b'V981_',b'V975_',b'V989_',b'V967_',b'V958_',b'V951_',
        b'V939_',b'V932_',b'V922_',b'WINDOWS_RFI_CONTEXT_JOIN',*FOREIGN)

def inspect(raw:bytes,rc:int,timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows second transfer frontier audit input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if TIME_RESULT.fullmatch(line)]
    prefix_valid=False
    verified=False
    type_ok=idle=queue=callback=admitted=visits=0
    if len(hits)==1 and not timed_out:
        i=hits[0]
        if not any(row.startswith(FOREIGN) for row in rows[:i+1]):
            _,prefix_valid=inspect_time(b'\n'.join(rows[:i+1])+b'\n',0,False)
            tail=rows[i+1:]
            scoped=[line for line in tail if line.startswith(SCOPED)]
            last=RESULT.fullmatch(scoped[-1]) if scoped else None
            if (rc==0 and prefix_valid and last and
                    scoped==[scoped[-1]] and tail and tail[-1]==scoped[-1]):
                t,idl,q,cb,adm,vis=map(int,last.groups())
                # Match the actual SiTransferArguments::admitted() predicate.
                # A non-admitted callsite is still an authentic frontier.
                if adm==int(bool(t and idl and q and cb)) and 1<=vis<=8192:
                    type_ok, idle, queue, callback, admitted, visits=t,idl,q,cb,adm,vis
                    verified=True
    exit_reason=('timeout' if timed_out else 'zero' if rc==0 else
                 'exception' if rc<0 or rc>=0xC0000000 else 'other')
    return (
        f'V981_WINDOWS_FRONTIER exit={exit_reason} '
        f'v975_prefix_valid={int(prefix_valid)} '
        f'original_transfer_callsite={int(verified)} '
        f'type={type_ok} idle={idle} queue_match={queue} '
        f'callback_known={callback} admitted={admitted} visits={visits} '
        'call_executed=0 boot_verified=0',
        verified,
    )

def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        time_diagnostic(line) or bool(RESULT.fullmatch(line)) or
        bool(FAULT.fullmatch(line))
    )
