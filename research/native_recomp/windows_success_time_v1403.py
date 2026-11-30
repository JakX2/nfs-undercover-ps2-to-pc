#!/usr/bin/env python3
"""Read-only V1403 original Windows successful-response post-alarm OS time audit.

A complete, authentic V1402 callback-prefix return is required in the same
native process. This verifier never loads or translates proprietary game code.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_callback_v1402 import (
    inspect as inspect_callback, diagnostic as callback_diagnostic, CALLBACK,
    callback_line_valid,
)
from audit_v1107_postalarm_time import RESULT as TIME, FAULT as TIME_FAULT

BEFORE_FORBIDDEN = (b'V1103_', b'V1107_', b'V1403_')
FAULT = re.compile(TIME_FAULT)


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1403 audit input')
    rows=raw.splitlines()
    callback_valid=time_valid=False
    occurrences=[i for i,line in enumerate(rows) if callback_line_valid(line)]
    if len(occurrences)==1:
        i=occurrences[0]
        if not any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
            # Authenticate every prior native Windows original function
            # through the V1400 SI transfer, V1401 fifth alarm and V1402
            # indirect callback prefix before accepting the next terminal.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,callback_valid=inspect_callback(prefix,0,False)
            time_valid=(callback_valid and rc==0 and not timed_out and
                        rows[i+1:]==[TIME])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1403_WINDOWS_SUCCESS_TIME exit={reason} '
        f'v1402_callback_prefix_valid={int(callback_valid)} '
        f'original_time_return={int(time_valid)} '
        f'token_held={int(time_valid)} boot_verified=0',
        time_valid,
    )


# Refusal-only V1403 diagnostics. These never decide whether execution passed.
# Capture only small decimal witness counts; refuse all other marker shapes.
TIME_FIELD_SHAPE = re.compile(
    rb'V1103_POSTALARM_TIME_RETURN original_return=1 leaves=([0-9]{1,3}) '
    rb'system_visits=([0-9]{1,3}) leaf_visits=([0-9]{1,3}) '
    rb'polls=([0-9]{1,3}) reads=([0-9]{1,3}) offset=1 token=3 '
    rb'held=1 saved_fields=38 continuation_executed=0 boot_verified=0'
)


def refusal_category(raw: bytes, rc: int, timed_out: bool=False) -> str:
    """Fixed public failure category, never an alternative to inspect()."""
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1403 diagnostic input')
    rows=raw.splitlines()
    occurrences=[i for i,line in enumerate(rows) if callback_line_valid(line)]
    if len(occurrences)!=1:
        return 'callback_cardinality'
    i=occurrences[0]
    if any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
        return 'early_time'
    _,callback_valid=inspect_callback(b'\n'.join(rows[:i+1])+b'\n',0,False)
    if not callback_valid:
        return 'callback_prefix'
    tail=rows[i+1:]
    if timed_out:
        return 'timeout'
    if any(line.startswith(b'V1103_POSTALARM_TIME_FAULT') for line in tail):
        return 'time_fault'
    if rc!=0:
        return 'nonzero_exit'
    if not tail:
        return 'time_absent'
    if any(line.startswith(b'V1103_POSTALARM_TIME_RETURN') and line!=TIME for line in tail):
        return 'time_metadata'
    if TIME in tail:
        return 'time_extra'
    if any(line.startswith(b'[CALL] ') for line in tail):
        return 'trace_tail'
    return 'other_tail'


def time_metadata_mask(raw: bytes, rc: int, timed_out: bool=False) -> int:
    """Bounded mismatch bits: leaves=1, system=2, leaf=4, polls=8, reads=16, shape=32."""
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1403 metadata input')
    if rc!=0 or timed_out:
        return 0
    rows=raw.splitlines()
    occurrences=[i for i,line in enumerate(rows) if callback_line_valid(line)]
    if len(occurrences)!=1:
        return 0
    i=occurrences[0]
    if any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
        return 0
    _,ok=inspect_callback(b'\n'.join(rows[:i+1])+b'\n',0,False)
    if not ok:
        return 0
    tail=rows[i+1:]
    if len(tail)!=1 or not tail[0].startswith(b'V1103_POSTALARM_TIME_RETURN '):
        return 32
    match=TIME_FIELD_SHAPE.fullmatch(tail[0])
    if match is None:
        return 32
    counts=tuple(map(int,match.groups()))
    expected=(3,25,18,1,3)
    return sum(1<<j for j,(actual,wanted) in enumerate(zip(counts,expected))
               if actual!=wanted)


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        callback_diagnostic(line) or line==TIME or FAULT.fullmatch(line) is not None
    )
