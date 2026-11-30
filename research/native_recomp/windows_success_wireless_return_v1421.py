#!/usr/bin/env python3
"""Read-only V1421 successful-response Windows original wireless setter return.

Require an independently authenticated same-process V1420 original wireless
callsite before the original V1121 setter/unlock-return terminal. Never
translate, link, launch or certify a complete native game boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_wireless_frontier_v1420 import (
    inspect as inspect_frontier, diagnostic as frontier_diagnostic, FRONTIER,
)
from audit_v1121_postalarm_wireless import (
    RESULT as WIRELESS, DIAG as WIRELESS_DIAG, FAULT as WIRELESS_FAULT,
)

BEFORE_FORBIDDEN=(b'V1118_',b'V1121_',b'V1421_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1421 audit input')
    rows=raw.splitlines()
    frontier_valid=wireless_valid=False
    occurrences=[i for i,line in enumerate(rows) if line==FRONTIER]
    if len(occurrences)==1:
        i=occurrences[0]
        if not any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:i]):
            # Authenticate V1400 successful queue, transfer, V1401 alarm,
            # V1402 callback, V1403 time and the exact V1420 original callsite.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,frontier_valid=inspect_frontier(prefix,0,False)
            wireless_valid=(frontier_valid and rc==0 and not timed_out and
                            rows[i+1:]==[WIRELESS])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1421_WINDOWS_SUCCESS_WIRELESS exit={reason} '
        f'v1420_frontier_prefix_valid={int(frontier_valid)} '
        f'original_wireless_return={int(wireless_valid)} '
        f'token_held={int(wireless_valid)} boot_verified=0',
        wireless_valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        frontier_diagnostic(line) or line==WIRELESS or
        re.fullmatch(WIRELESS_DIAG,line) is not None or
        re.fullmatch(WIRELESS_FAULT,line) is not None
    )


# Diagnostic-only categories and a five-bit metadata mask for the first
# authenticated V1421 wireless setter return. Neither can authenticate
# original execution or change the strict inspect() result.
#
# Bits: visits=1, stores=2, terminal shape/other fields=4. Reserved=0.
WIRELESS_FIELD_SHAPE = re.compile(
    rb'V1118_POSTALARM_WIRELESS_RETURN original_setter=1 '
    rb'original_unlock=1 changed=0 visits=([0-9]{1,3}) '
    rb'stores=([0-9]{1,3}) token=3 held=1 saved_fields=38 '
    rb'continuation_executed=0 boot_verified=0'
)


def _prefix_state(raw: bytes) -> tuple[list[bytes], int, bool, bool]:
    rows=raw.splitlines()
    occurrences=[i for i,line in enumerate(rows) if line==FRONTIER]
    if len(occurrences)!=1:
        return rows,-1,False,False
    i=occurrences[0]
    early=any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i])
    if early:
        return rows,i,False,True
    _,ok=inspect_frontier(b'\n'.join(rows[:i+1])+b'\n',0,False)
    return rows,i,ok,False


def refusal_category(raw: bytes, rc: int, timed_out: bool=False) -> str:
    """Fixed public enum. No private PCs, function identities or raw rows."""
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1421 diagnostic input')
    rows,i,prior,early=_prefix_state(raw)
    if i<0:
        return 'frontier_cardinality'
    if early:
        return 'early_wireless'
    if not prior:
        return 'frontier_prefix'
    tail=rows[i+1:]
    if timed_out:
        return 'timeout'
    if any(row.startswith(b'V1118_POSTALARM_WIRELESS_FAULT') for row in tail):
        return 'wireless_fault'
    if rc!=0:
        return 'nonzero_exit'
    if not tail:
        return 'wireless_absent'
    if any(row.startswith(b'V1118_POSTALARM_WIRELESS_RETURN ') and row!=WIRELESS
           for row in tail):
        return 'wireless_metadata'
    if WIRELESS in tail:
        return 'wireless_extra'
    if any(row.startswith(b'[CALL] ') for row in tail):
        return 'trace_tail'
    return 'other_tail'


def wireless_metadata_mask(raw: bytes, rc: int, timed_out: bool=False) -> int:
    """Bounded mismatch bits, never raw owner metadata or a passed witness."""
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1421 metadata input')
    if rc!=0 or timed_out:
        return 0
    rows,i,prior,early=_prefix_state(raw)
    if i<0 or early or not prior:
        return 0
    tail=rows[i+1:]
    if (len(tail)!=1 or
            not tail[0].startswith(b'V1118_POSTALARM_WIRELESS_RETURN ')):
        return 4
    match=WIRELESS_FIELD_SHAPE.fullmatch(tail[0])
    if match is None:
        return 4
    actual_visits,actual_stores=map(int,match.groups())
    return ((1 if actual_visits!=66 else 0) |
            (2 if actual_stores!=12 else 0))
