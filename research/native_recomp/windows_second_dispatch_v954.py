#!/usr/bin/env python3
"""Fail-closed Windows V954 second SI dispatcher audit, after original V949."""
from __future__ import annotations
import re
from windows_startup_scope_v434 import MAX_LOG
from windows_second_vector_v949 import (
    inspect as inspect_vector, diagnostic as vector_diagnostic,
    RESULT as VECTOR_RESULT,
)
BEGIN=b'V951_DISPATCH_BEGIN captured_context=1 held_token=1'
EDGES=tuple(f'V951_DISPATCH_EDGE n={i}'.encode() for i in range(1,6))
RESULT=re.compile(
    rb'V951_DISPATCH_RESULT original_dispatcher=1 original_leaves=4 '
    rb'pi_reads=1 handler_entry=1 saved_fields=38 visits=([1-9][0-9]{0,3}) '
    rb'device_held=1 handler_instruction_executed=0 boot_verified=0'
)
FAULT=re.compile(
    rb'V951_DISPATCH_INVALID kind=[1-4] stage=[0-6] '
    rb'reason=[0-5] visits=[0-9]{1,4}'
)
SCOPED=(b'V951_',b'V939_',b'V932_',b'V922_',b'WINDOWS_RFI_CONTEXT_JOIN')

def inspect(raw:bytes,rc:int,timed_out:bool=False)->tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows second dispatcher audit input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if VECTOR_RESULT.fullmatch(line)]
    prefix_valid=False
    verified=False
    visits=0
    if len(hits)==1 and not timed_out:
        i=hits[0]
        if not any(line.startswith(b'V951_') for line in rows[:i+1]):
            # Authenticate the complete original Windows RFI + V939 sequence.
            _,prefix_valid=inspect_vector(b'\n'.join(rows[:i+1])+b'\n',0,False)
            tail=rows[i+1:]
            scoped=[line for line in tail if line.startswith(SCOPED)]
            last=RESULT.fullmatch(scoped[-1]) if scoped else None
            if (prefix_valid and rc==0 and last and
                    scoped==[BEGIN,*EDGES,scoped[-1]] and tail and
                    tail[-1]==scoped[-1] and 1<=int(last[1])<=2048):
                visits=int(last[1])
                verified=True
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xC0000000 else 'other')
    return (
        f'V954_WINDOWS_DISPATCH exit={reason} '
        f'v949_prefix_valid={int(prefix_valid)} '
        f'original_dispatcher={int(verified)} handler_entry={int(verified)} '
        f'visits={visits} handler_instruction_executed=0 boot_verified=0',
        verified,
    )

def diagnostic(line:bytes)->bool:
    return type(line) is bytes and (
        vector_diagnostic(line) or bool(FAULT.fullmatch(line)) or
        line==BEGIN or line in EDGES or bool(RESULT.fullmatch(line))
    )
