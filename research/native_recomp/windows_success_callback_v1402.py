#!/usr/bin/env python3
"""Read-only successful Windows V1402 original fifth-alarm → callback audit.

No original input, code generation, runtime activation or game boot.
A verified same-process V1401 alarm return is an independent predecessor;
a later callback failure must not erase that narrower evidence.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from audit_v1101_postalarm import RESULT as SHARED_CALLBACK_PATTERN
from windows_success_alarm_v1401 import (
    inspect as inspect_alarm, diagnostic as alarm_diagnostic, ALARM,
)

CALLBACK = (
    b'V1095_AFTER_ALARM_PREFIX original_indirect=1 original_prologue=1 '
    b'save_return=1 suffix_visits=2 visits=13 writes=8 token=3 held=1 '
    b'saved_fields=38 continuation_executed=0 boot_verified=0'
)
FAULT = re.compile(rb'V1095_AFTER_ALARM_FAULT route=[1-6] prefix=[0-4] stage=[0-2]')
BEFORE_FORBIDDEN = (b'V1095_', b'V1097_', b'V1402_')
INACTIVE = b'V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0'
# Three bounded callback counts; all other original witness fields are fixed.
CALLBACK_FIELD_SHAPE = re.compile(
    rb'V1095_AFTER_ALARM_PREFIX original_indirect=1 original_prologue=1 '
    rb'save_return=1 suffix_visits=([0-9]{1,3}) visits=([0-9]{1,3}) '
    rb'writes=([0-9]{1,3}) token=3 held=1 saved_fields=38 '
    rb'continuation_executed=0 boot_verified=0'
)


def callback_line_valid(row: bytes) -> bool:
    """Strict V1095 row with V1101's original-verified dynamic suffix bound.

    The static CALLBACK row is a two-visit synthetic test fixture, not a
    production requirement. Native suffix traversal checks original labels.
    """
    if type(row) is not bytes:
        return False
    m=re.fullmatch(SHARED_CALLBACK_PATTERN,row)
    return m is not None and int(m.group(1))<=256


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1402 audit input')
    rows=raw.splitlines()
    alarm_valid=callback_valid=False
    alarm_positions=[i for i,line in enumerate(rows) if line==ALARM]
    if len(alarm_positions)==1:
        i=alarm_positions[0]
        if not any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
            # Authenticate exactly the native V1400 + V1087 + V1048 prefix,
            # independent of a later exception, timeout or callback refusal.
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,alarm_valid=inspect_alarm(prefix,0,False)
            callback_valid=(alarm_valid and rc==0 and not timed_out and
                            len(rows[i+1:])==1 and callback_line_valid(rows[i+1]))
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1402_WINDOWS_SUCCESS_CALLBACK exit={reason} '
        f'v1401_alarm_prefix_valid={int(alarm_valid)} '
        f'original_callback_prefix={int(callback_valid)} '
        f'token_held={int(callback_valid)} boot_verified=0',
        callback_valid,
    )


def refusal_category(raw: bytes, rc: int, timed_out: bool=False) -> str:
    """Bounded public failure class, never a substitute for inspect().

    Expose no guest instruction, address, register, file path, count of game
    functions, or exact malformed witness. A correct prefix may survive a
    later callback refusal, but it does not authenticate that callback.
    """
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1402 diagnostic input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if line==ALARM]
    if len(hits)!=1:
        return 'alarm_cardinality'
    i=hits[0]
    if any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
        return 'early_callback'
    prefix=b'\n'.join(rows[:i+1])+b'\n'
    _,alarm_valid=inspect_alarm(prefix,0,False)
    if not alarm_valid:
        return 'alarm_prefix'
    tail=rows[i+1:]
    if timed_out:
        return 'timeout'
    if INACTIVE in tail:
        return 'callback_disabled'
    if any(line.startswith(b'V1095_AFTER_ALARM_FAULT') for line in tail):
        return 'callback_fault'
    if rc!=0:
        return 'nonzero_exit'
    if not tail:
        return 'callback_absent'
    if any(line.startswith(b'V1095_AFTER_ALARM_PREFIX') and not callback_line_valid(line) for line in tail):
        return 'callback_metadata'
    if any(callback_line_valid(line) for line in tail):
        return 'callback_extra'
    if any(line.startswith(b'[CALL] ') for line in tail):
        return 'trace_tail'
    return 'other_tail'


def callback_metadata_mask(raw: bytes, rc: int, timed_out: bool=False) -> int:
    """Bounded failure bits: suffix=1, visits=2, writes=4, shape=8.

    Never print original counts, addresses, registers, symbols or paths.
    This classifier cannot authorize a callback success.
    """
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1402 metadata input')
    if rc!=0 or timed_out:
        return 0
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if line==ALARM]
    if len(hits)!=1 or any(row.startswith(BEFORE_FORBIDDEN) for row in rows[:hits[0]]):
        return 0
    _,ok=inspect_alarm(b'\n'.join(rows[:hits[0]+1])+b'\n',0,False)
    if not ok:
        return 0
    tail=rows[hits[0]+1:]
    if len(tail)!=1 or not tail[0].startswith(b'V1095_AFTER_ALARM_PREFIX '):
        return 8
    match=CALLBACK_FIELD_SHAPE.fullmatch(tail[0])
    if match is None:
        return 8
    suffix,visits,writes=map(int,match.groups())
    # A canonical 1..256 suffix is verified by the shared V1101 contract.
    return ((1 if not (1<=suffix<=256 and match.group(1)==str(suffix).encode('ascii')) else 0) |
            (2 if visits!=13 else 0) |
            (4 if writes!=8 else 0))


def diagnostic(row: bytes) -> bool:
    return type(row) is bytes and (
        alarm_diagnostic(row) or callback_line_valid(row) or row==INACTIVE or
        FAULT.fullmatch(row) is not None
    )
