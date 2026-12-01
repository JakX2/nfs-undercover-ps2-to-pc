#!/usr/bin/env python3
"""Read-only census of the longest independently authenticated Windows prefix.

A later crash/timeout may not erase an earlier complete guest witness.
Each stage is re-verified using its existing strict same-process auditor on
the actual log prefix. Artificially passing rc=0 to that *prefix* auditor
does not certify that the overall process exited cleanly.
No original binaries, addresses, symbols or instruction data are exposed.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_original_runtime_reason_v1403 import UNKNOWN, NULL_PC, CPU_CRASH, CPU_EXIT
from audit_v1114_postalarm_frontier import DIAG as WIRELESS_DIAG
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


def summary(raw: bytes, rc: int, timed_out: bool=False, *, planned: str | None=None) -> str:
    """Fixed privacy-safe result; never an original full-boot claim."""
    if type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or type(timed_out) is not bool:
        raise ValueError('Windows original-prefix summary input')
    names=tuple(name for name,_,_ in STAGES)
    if planned is not None and (type(planned) is not str or planned not in names):
        raise ValueError('Windows original-prefix planned stage')
    stage,end=longest(raw)
    rows=raw.splitlines()
    passed=names.index(stage)+1 if stage in names else 0
    reason=('timeout' if timed_out else 'zero' if rc==0 else
            'exception' if rc<0 or rc>=0xc0000000 else 'other')
    complete=(stage!='none' and end==len(rows)-1 and rc==0 and not timed_out)
    unknown=any(row.startswith(UNKNOWN) for row in rows)
    # An unknown dispatch may recover via fallback. Report presence
    # independently; only classify an unresolved post-prefix observation
    # as a stop category, never as proof of the cause of the exit.
    tail_unknown=any(row.startswith(UNKNOWN) for row in rows[end+1:])
    tail_null=any(row.startswith(NULL_PC) for row in rows[end+1:])
    tail_crash=any(row.startswith(CPU_CRASH) for row in rows[end+1:])
    shutdown=any(row.startswith(CPU_EXIT) for row in rows)
    # Keep real process termination separate from advisory host output.
    # A null branch alone may not establish a crash or exit cause.
    if timed_out:stop='timeout'
    elif reason=='exception':stop='exception_exit'
    elif rc==126:stop='exit_126'
    elif rc!=0:stop='nonzero_exit'
    elif complete and planned==stage:stop='planned_terminal'
    elif complete and planned is not None and passed<names.index(planned)+1:stop='early_witness'
    elif passed:stop='zero_unverified_tail'
    else:stop='zero_no_verified_boundary'
    first_unverified=(names[passed] if planned is not None and
                      passed<names.index(planned)+1 else 'none')
    return (f'NATIVE_ORIGINAL_PREFIX stage={stage} authenticated={int(stage!="none")} '
            f'process_exit={reason} boundaries={passed} total={len(names)} '
            f'planned={planned or "unspecified"} stop={stop} unknown_dispatch_seen={int(unknown)} '
            f'first_unverified={first_unverified} tail_unknown_dispatch={int(tail_unknown)} '
            f'tail_null_pc={int(tail_null)} tail_cpu_crash={int(tail_crash)} '
            f'cpu_shutdown_seen={int(shutdown)} terminal_clean={int(complete)} boot_verified=0')


def wireless_regression(raw: bytes) -> str:
    """Fixed regression row: observed count is not automatically verified."""
    stage,_=longest(raw)
    rows=[row for row in raw.splitlines() if row.startswith(b'V1111_POSTALARM_FRONTIER ')]
    expected=23
    observed='unavailable'
    if not rows:status='missing'
    elif len(rows)!=1:status='duplicate'
    elif re.fullmatch(WIRELESS_DIAG,rows[0]) is None:status='malformed'
    else:
        count=int(re.search(rb' visits=([1-9][0-9]?) ',rows[0]).group(1))
        observed=str(count)
        if count!=expected:status='drift'
        elif stage in tuple(name for name,_,_ in STAGES)[4:]:status='matched'
        else:status='unverified'
    # Only the authenticated fixed witness may contribute its other
    # fields. Drift remains an observed bounded count, not a valid path.
    witness=(' '+FRONTIER.decode('ascii').split(' ',1)[1].removesuffix(' boot_verified=0')
             if status=='matched' else '')
    return (f'NATIVE_WIRELESS_REGRESSION expected={expected} observed={observed} '
            f'status={status}{witness} boot_verified=0')
