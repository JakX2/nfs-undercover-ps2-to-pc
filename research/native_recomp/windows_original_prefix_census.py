#!/usr/bin/env python3
"""Read-only census of the longest independently authenticated Windows prefix.

A later crash/timeout may not erase an earlier complete guest witness.
Each stage is re-verified using its existing strict same-process auditor on
the actual log prefix. Artificially passing rc=0 to that *prefix* auditor
does not certify that the overall process exited cleanly.
No original binaries, addresses, symbols or instruction data are exposed.
"""
from __future__ import annotations

from windows_startup_scope_v434 import MAX_LOG
from windows_success_third_v1400 import inspect as third, THIRD_RESULT
from windows_success_alarm_v1401 import inspect as alarm, ALARM
from windows_success_callback_v1402 import (
    inspect as callback, callback_line_valid,
)
from windows_success_time_v1403 import inspect as time, TIME
from windows_success_wireless_frontier_v1420 import inspect as frontier, FRONTIER
from windows_success_wireless_return_v1421 import inspect as wireless, WIRELESS
from windows_success_suffix_v1422 import inspect as suffix, SUFFIX
from windows_success_handler_return_v1430 import (
    inspect as handler, HANDLER_RETURN,
)
from windows_success_rfi_v1440 import inspect as rfi, VECTOR
from windows_success_dispatch_v1450 import inspect as dispatch, DISPATCH
from windows_success_ack_v1460 import inspect as ack, ACK
from windows_success_ack_helper_v1461 import inspect as helper, HELPER
from windows_success_ack_callback_v1462 import (
    inspect as ack_callback, callback_line_valid as ack_callback_line_valid,
)

# V1095 suffix and V1180 nested callback visits are original-label authenticated
# bounded 1..256 values; all other terminals have exact byte witnesses.
STAGES = (
    ('v1400', THIRD_RESULT, third),
    ('v1401', ALARM, alarm),
    ('v1402', callback_line_valid, callback),
    ('v1403', TIME, time),
    ('v1420', FRONTIER, frontier),
    ('v1421', WIRELESS, wireless),
    ('v1422', SUFFIX, suffix),
    ('v1430', HANDLER_RETURN, handler),
    ('v1440', VECTOR, rfi),
    ('v1450', DISPATCH, dispatch),
    ('v1460', ACK, ack),
    ('v1461', HELPER, helper),
    ('v1462', ack_callback_line_valid, ack_callback),
)


def longest(raw: bytes) -> tuple[str, int]:
    """Highest strict same-process prefix and index, or ('none', -1).

    Does not claim the last stage's terminal if the real process later
    failed. Later, unrelated log rows never substitute for the prior proof.
    """
    if type(raw) is not bytes or len(raw)>MAX_LOG:
        raise ValueError('Windows original-prefix input')
    rows=raw.splitlines()
    stage='none'
    end=-1
    for name,marker,inspector in STAGES:
        if type(marker) is bytes:
            hits=[i for i,line in enumerate(rows) if line==marker]
        else:
            hits=[i for i,line in enumerate(rows) if marker(line)]
        if len(hits)!=1 or hits[0]<=end:
            break
        pos=hits[0]
        prefix=b'\n'.join(rows[:pos+1])+b'\n'
        _,verified=inspector(prefix,0,False)
        if not verified:
            break
        end=pos
        stage=name
    return stage,end


def summary(raw: bytes, rc: int, timed_out: bool=False) -> str:
    """Fixed privacy-safe result; never an original full-boot claim."""
    if type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or type(timed_out) is not bool:
        raise ValueError('Windows original-prefix summary input')
    stage,end=longest(raw)
    rows=raw.splitlines()
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    complete=(stage!='none' and end==len(rows)-1 and rc==0 and not timed_out)
    return (f'NATIVE_ORIGINAL_PREFIX stage={stage} authenticated={int(stage!="none")} '
            f'process_exit={reason} terminal_clean={int(complete)} '
            f'boot_verified=0')
