#!/usr/bin/env python3
"""Fail-closed Windows full-image second vector/trampoline execution audit.

Require the entire authenticated original Windows V926 RFI prefix and then
the ordered original V939 vector/trampoline result in that SAME native
process. Do not equate synthetic checkpoint harnesses with full-image boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_native_rfi_v926 import (
    inspect as inspect_rfi, diagnostic as rfi_diagnostic,
    RESULT as RFI_RESULT
)

TRAMP = b'V939_SECOND_TRAMPOLINE original_vector=1 partial_context=1'
RESULT = re.compile(
    rb'V939_SECOND_RESULT original_vector=1 original_trampoline=1 '
    rb'saved_fields=38 vector_visits=([1-9][0-9]{0,2}) '
    rb'trampoline_visits=([1-9][0-9]{0,2}) '
    rb'second_dispatcher_entry=1 device_held=1 '
    rb'dispatcher_instruction_executed=0 boot_verified=0'
)
FAULT = re.compile(
    rb'V939_SECOND_INVALID kind=[1-4] reason=[0-6] stage=[0-3] '
    rb'vector=[0-9]{1,3} trampoline=[0-9]{1,3} '
    rb'gpr_mask=[0-9]{1,10} special_mask=[0-9]{1,2}'
)
SCOPED = (
    b'V939_', b'V932_', b'V922_', b'WINDOWS_RFI_CONTEXT_JOIN'
)

def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows second vector audit input')
    rows=raw.splitlines()
    hit=[i for i,line in enumerate(rows) if RFI_RESULT.fullmatch(line)]
    prefix_valid=False
    done=False
    vector_visits=0
    trampoline_visits=0
    if len(hit)==1 and not timed_out:
        i=hit[0]
        if not any(line.startswith(b'V939_') for line in rows[:i+1]):
            # Authenticate every preceding original handler, saved-context,
            # scheduler, genuine RFI and pending vector entry marker.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,prefix_valid=inspect_rfi(prefix,0,False)
            tail=rows[i+1:]
            scoped=[line for line in tail if line.startswith(SCOPED)]
            match=RESULT.fullmatch(scoped[-1]) if scoped else None
            if (prefix_valid and rc==0 and match and
                    scoped==[TRAMP,scoped[-1]] and tail and
                    tail[-1]==scoped[-1] and
                    1<=int(match[1])<=128 and 1<=int(match[2])<=128):
                vector_visits=int(match[1])
                trampoline_visits=int(match[2])
                done=True
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xC0000000 else 'other')
    return (
        f'V949_WINDOWS_SECOND_VECTOR exit={reason} '
        f'rfi_prefix_valid={int(prefix_valid)} '
        f'second_vector={int(done)} original_trampoline={int(done)} '
        f'saved_fields={38*int(done)} vector_visits={vector_visits} '
        f'trampoline_visits={trampoline_visits} '
        'dispatcher_instruction_executed=0 boot_verified=0',
        done,
    )

def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and bool(
        rfi_diagnostic(line) or FAULT.fullmatch(line)
    )
