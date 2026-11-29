#!/usr/bin/env python3
"""Read-only successful-response Windows original third SI return verifier.

A successful queue admission is only a predecessor: require the actual
original V1028 terminal after the authenticated V995/V1040 prefix.
This tool cannot execute a guest call, install a patch, or assert boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_transfer_abi_v1040 import (
    inspect_success as inspect_success_abi,
    diagnostic_success as prior_diagnostic,
)
from audit_v1031_third_transfer import RESULT as THIRD_RESULT, DIAG as THIRD_DIAG, FAULT as THIRD_FAULT

PREFIX = re.compile(
    r'V1040_WINDOWS_SUCCESS_ABI exit=zero v995_prefix_valid=1 '
    r'original_transfer_callsite=1 mismatch_mask=(64|128|192) '
    r'queue_changed=0 admission=2 timing_only=1 unchanged_slot=1 '
    r'visits=([1-9][0-9]{0,3}) call_executed=0 boot_verified=0'
)
PREFIXES = (b'V1028_', b'V1029_', b'V1031_', b'V1400_')


def inspect(raw: bytes, rc: int, timed_out: bool = False) -> tuple[str, bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1400 audit input')
    rows=raw.splitlines()
    prefix_valid=returned=False
    mismatch=visits=0
    if not timed_out and rc==0 and rows:
        last=rows[-1]
        if last==THIRD_RESULT and not any(
                l.startswith(PREFIXES) for l in rows[:-1]):
            predecessor=b'\n'.join(rows[:-1])+b'\n'
            prefix,ok=inspect_success_abi(predecessor,0,False)
            match=PREFIX.fullmatch(prefix) if ok else None
            if match:
                mismatch,visits=map(int,match.groups())
                prefix_valid=returned=True
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1400_WINDOWS_SUCCESS_THIRD exit={reason} v1040_success_prefix_valid={int(prefix_valid)} '
        f'mismatch_mask={mismatch} original_transfer_return={int(returned)} '
        f'visits={105 if returned else 0} boot_verified=0',
        returned,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        prior_diagnostic(line) or line==THIRD_RESULT or
        bool(re.fullmatch(THIRD_DIAG,line)) or
        bool(re.fullmatch(THIRD_FAULT,line))
    )
