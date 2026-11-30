#!/usr/bin/env python3
"""Read-only, bounded V1403 owner Windows failure-stage census.

Only category names, capped cardinalities and process-exit class leave
the private runner. This is advisory diagnostics, NEVER a guest execution
authenticator or a replacement for existing strict same-process auditors.
"""
from __future__ import annotations

from windows_startup_scope_v434 import MAX_LOG
from windows_success_third_v1400 import THIRD_RESULT
from windows_success_alarm_v1401 import ALARM
from windows_success_callback_v1402 import callback_line_valid
from windows_success_time_v1403 import TIME

# Fixed public categories. Diagnostic rows are untrusted and cannot certify
# native progress, even when their shape resembles an authentic guest witness.
FAULTS=(
    (b'V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0','callback_gate'),
    (b'V958_ACK_INVALID ','second_ack'),
    (b'V989_SHARED_REFUSAL ','shared_time'),
    (b'V1103_POSTALARM_TIME_FAULT ','os_time'),
    (b'V1095_AFTER_ALARM_FAULT ','callback'),
    (b'V1048_THIRD_ALARM_FAULT ','alarm'),
    (b'V1028_THIRD_FAULT ','third_transfer'),
    (b'V1151_HELD_EPILOGUE_FAULT ','held_epilogue'),
    (b'V995_SUCCESS_FRONTIER_INVALID ','si_frontier'),
)


def profile(raw:bytes, rc:int, timed_out:bool=False)->str:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1403 fault census input')
    rows=raw.splitlines()
    def cardinality(predicate):
        return min(2,sum(bool(predicate(row)) for row in rows))
    third=cardinality(lambda row:row==THIRD_RESULT)
    alarm=cardinality(lambda row:row==ALARM)
    callback=cardinality(callback_line_valid)
    observed_time=cardinality(lambda row:row==TIME)
    families={
        name for row in rows for needle,name in FAULTS
        if (row==needle if needle.endswith(b' boot_verified=0') else row.startswith(needle))
    }
    fault=next(iter(families)) if len(families)==1 else 'multiple' if families else 'none'
    # Indices are public source-defined category slots, never guest fields.
    # Preserve simultaneous low-level + shared-time rejects without printing
    # their private counters or register state.
    fault_mask=sum(1<<i for i,(_,name) in enumerate(FAULTS) if name in families)
    status='timeout' if timed_out else 'zero' if rc==0 else (
        'exception' if rc<0 or rc>=0xc0000000 else 'other')
    return (
        f'V1403_WINDOWS_EXIT_CENSUS '
        f'v1400={third} v1401={alarm} v1402={callback} v1403={observed_time} '
        f'fault={fault} exit={status} fault_mask={fault_mask} raw_present={int(bool(raw))} '
        f'boot_verified=0'
    )
