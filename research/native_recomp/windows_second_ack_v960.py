#!/usr/bin/env python3
"""Windows V960 second original SI W1C audit after V926, V939 and V951."""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_second_dispatch_v954 import (
    inspect as inspect_dispatch,
    diagnostic as dispatch_diagnostic,
    RESULT as DISPATCH_RESULT,
)

BEGIN=b'V958_ACK_BEGIN original_handler=1 exclusive_device=1'
RESULT=re.compile(
    rb'V958_ACK_RESULT original_w1c=1 next_label=1 saved_fields=38 '
    rb'token_preserved=1 visits=([1-9][0-9]{0,3}) '
    rb'reads=([1-9][0-9]{0,2}) writes=([1-9][0-9]{0,2}) boot_verified=0'
)
FAULT=re.compile(
    rb'V958_ACK_INVALID kind=[1-8] stage=[0-3] reason=[0-5] '
    rb'call_reason=[0-5] visits=[0-9]{1,4}'
)
SCOPED=(b'V958_',b'V951_',b'V939_',b'V932_',b'V922_',b'WINDOWS_RFI_CONTEXT_JOIN')

def inspect(raw:bytes,rc:int,timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows second ACK audit input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if DISPATCH_RESULT.fullmatch(line)]
    prefix_valid=False
    verified=False
    visits=reads=writes=0
    if len(hits)==1 and not timed_out:
        i=hits[0]
        if not any(row.startswith(b'V958_') for row in rows[:i+1]):
            # Authenticate all original Windows stages, including V951's
            # second dispatcher and handler entry, from the same raw process.
            _,prefix_valid=inspect_dispatch(b'\n'.join(rows[:i+1])+b'\n',0,False)
            tail=rows[i+1:]
            scoped=[line for line in tail if line.startswith(SCOPED)]
            match=RESULT.fullmatch(scoped[-1]) if scoped else None
            if (rc==0 and prefix_valid and match and scoped==[BEGIN,scoped[-1]] and
                    tail and tail[-1]==scoped[-1]):
                v,r,w=map(int,match.groups())
                if 1<=v<=8192 and r>=1 and w>=1 and r+w<=128:
                    visits,reads,writes=v,r,w
                    verified=True
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xC0000000 else 'other')
    return (
        f'V960_WINDOWS_ACK exit={reason} v954_prefix_valid={int(prefix_valid)} '
        f'original_w1c={int(verified)} next_label={int(verified)} '
        f'saved_fields={38*int(verified)} token_preserved={int(verified)} '
        f'visits={visits} reads={reads} writes={writes} boot_verified=0',
        verified,
    )

def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        dispatch_diagnostic(line) or line==BEGIN or bool(RESULT.fullmatch(line)) or
        bool(FAULT.fullmatch(line))
    )
