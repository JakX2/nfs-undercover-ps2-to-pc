#!/usr/bin/env python3
"""Read-only successful Windows V1402 original fifth-alarm → callback audit.

No original input, code generation, runtime activation or game boot.
A verified same-process V1401 alarm return is an independent predecessor;
a later callback failure must not erase that narrower evidence.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_success_alarm_v1401 import (
    inspect as inspect_alarm, diagnostic as alarm_diagnostic, ALARM,
)

CALLBACK = (
    b'V1095_AFTER_ALARM_PREFIX original_indirect=1 original_prologue=1 '
    b'save_return=1 suffix_visits=2 visits=9 writes=4 token=3 held=1 '
    b'saved_fields=38 continuation_executed=0 boot_verified=0'
)
FAULT = re.compile(rb'V1095_AFTER_ALARM_FAULT route=[1-6] prefix=[0-4] stage=[0-2]')
BEFORE_FORBIDDEN = (b'V1095_', b'V1097_', b'V1402_')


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
                            rows[i+1:]==[CALLBACK])
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1402_WINDOWS_SUCCESS_CALLBACK exit={reason} '
        f'v1401_alarm_prefix_valid={int(alarm_valid)} '
        f'original_callback_prefix={int(callback_valid)} '
        f'token_held={int(callback_valid)} boot_verified=0',
        callback_valid,
    )


def diagnostic(row: bytes) -> bool:
    return type(row) is bytes and (
        alarm_diagnostic(row) or row==CALLBACK or
        FAULT.fullmatch(row) is not None
    )
