#!/usr/bin/env python3
"""Read-only V1401 original Windows successful-response alarm-return audit.

The owner may only advance here after proving a genuine native V1400
third SI transfer return in the *same process*. This module installs
nothing and cannot authorize original execution or boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_third_v1400 import inspect as third_inspect, diagnostic as third_diagnostic
from audit_v1031_third_transfer import RESULT as THIRD
from audit_v1054_third_alarm import (
    RESULT as ALARM_PATTERN, FAULT as ALARM_FAULT,
    SEAM as ALARM_SEAM, ACKFAULT as ALARM_ACK_FAULT,
)

ALARM = ALARM_PATTERN
HANDOFF = b'V1087_ALARM_HANDOFF started=1 first=1 stage=1 reason=0'
BEFORE_FORBIDDEN = (b'V1048_', b'V1054_', b'V1087_', b'V1401_')


def inspect(raw: bytes, rc: int, timed_out: bool=False) -> tuple[str,bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1401 audit input')
    rows=raw.splitlines()
    # A complete, independently authenticated third-transfer return is
    # already evidence even if the later alarm fails or the host times out.
    # Do not let a failed suffix erase that narrower original-code witness.
    prefix_valid=alarm_valid=False
    handoff=False
    positions=[i for i,line in enumerate(rows) if line==THIRD]
    if len(positions)==1:
        i=positions[0]
        if not any(line.startswith(BEFORE_FORBIDDEN) for line in rows[:i]):
            prefix=b'\n'.join(rows[:i+1])+b'\n'
            _,prefix_valid=third_inspect(prefix,0,False)
            tail=rows[i+1:]
            # This native route always prints V1087 before V1048.
            # An isolated alarm terminal is not a valid owner-original
            # execution witness even when every earlier byte is authentic.
            if (prefix_valid and rc==0 and not timed_out and
                    tail==[HANDOFF,ALARM]):
                alarm_valid=True
                handoff=True
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1401_WINDOWS_SUCCESS_ALARM exit={reason} v1400_prefix_valid={int(prefix_valid)} '
        f'original_alarm_return={int(alarm_valid)} handoff={int(handoff)} '
        f'token_held={int(alarm_valid)} boot_verified=0',
        alarm_valid,
    )


def diagnostic(row: bytes) -> bool:
    return type(row) is bytes and (
        third_diagnostic(row) or row==HANDOFF or
        any(re.fullmatch(rule,row) for rule in
            (ALARM_PATTERN, ALARM_FAULT, ALARM_SEAM, ALARM_ACK_FAULT))
    )
