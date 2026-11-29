#!/usr/bin/env python3
"""Read-only Windows V1040 queue/history/six-argument SI admission audit."""
from __future__ import annotations
import re
from windows_startup_scope_v434 import MAX_LOG
from windows_second_time_v975 import inspect as inspect_time, RESULT as TIME_RESULT
from windows_second_frontier_v981 import RESULT as FRONTIER, diagnostic as prior_diag

DETAIL = re.compile(rb'V1034_QUEUE_DETAIL mismatch_mask=([0-9]{1,3}) slot_kind=([0-2]) arg_time_zero=([01]) queue_time_zero=([01])')
HISTORY = re.compile(rb'V1037_QUEUE_HISTORY initial_mismatch=([0-9]{1,3}) current_mismatch=([0-9]{1,3}) changed=([0-9]{1,3}) initial_slot_kind=([0-2]) samples=([1-9][0-9]{0,3})')
ABI = re.compile(rb'V1040_TRANSFER_ABI admission=([0-2]) timing_only=([01]) unchanged_slot=([01]) call_executed=0 boot_verified=0')
FAULT = re.compile(rb'V958_ACK_INVALID kind=18 stage=[0-5] reason=[0-5] call_reason=[0-5] visits=[0-9]{1,4}')


def inspect(raw: bytes, rc: int, timed_out: bool = False) -> tuple[str, bool]:
    return _inspect(raw, rc, timed_out, successful_response=False)


def inspect_success(raw: bytes, rc: int, timed_out: bool = False) -> tuple[str, bool]:
    """Require the successful V995 direct branch from this same process."""
    return _inspect(raw, rc, timed_out, successful_response=True)


def _inspect(raw: bytes, rc: int, timed_out: bool, *, successful_response: bool) -> tuple[str, bool]:
    if (type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int or
            type(timed_out) is not bool):
        raise ValueError('Windows V1040 audit input')
    rows=raw.splitlines()
    hits=[i for i,line in enumerate(rows) if TIME_RESULT.fullmatch(line)]
    prefix=valid=False
    mismatch=changed=decision=timing=unchanged=visits=0
    if len(hits)==1 and not timed_out:
        i=hits[0]
        tail=rows[i+1:]
        if successful_response:
            # Strip only the three exact ABI diagnostic records when
            # validating the predecessor. Preserve every original V995
            # execution record, including its direct-transfer frontier.
            from windows_success_frontier_v995 import inspect as inspect_success_frontier
            if (len(tail)==4 and DETAIL.fullmatch(tail[0]) and
                    HISTORY.fullmatch(tail[1]) and FRONTIER.fullmatch(tail[2]) and
                    ABI.fullmatch(tail[3])):
                _,prefix=inspect_success_frontier(
                    b'\n'.join(rows[:i+1]+[tail[2]])+b'\n',0,False)
        else:
            _,prefix=inspect_time(b'\n'.join(rows[:i+1])+b'\n',0,False)
        if prefix and rc==0 and len(tail)==4:
            d,h,f,a=(DETAIL.fullmatch(tail[0]),HISTORY.fullmatch(tail[1]),
                      FRONTIER.fullmatch(tail[2]),ABI.fullmatch(tail[3]))
            if d and h and f and a:
                mask,kind,arg_time_zero,queue_time_zero=map(int,d.groups())
                initial,current,dirty,original_kind,samples=map(int,h.groups())
                typ,idle,queue,known,legacy,count=map(int,f.groups())
                admission,tail_only,same_slot=map(int,a.groups())
                if (max(mask,initial,current,dirty)<=255 and
                        1<=samples<=8192 and 1<=count<=8192 and
                        mask==current and queue==int(mask==0) and
                        legacy==int(bool(typ and idle and queue and known)) and
                        # In both captures, queued[0] equals channel iff
                        # bit 0 of that 8-word packet mismatch is clear.
                        (kind==1)==(bool(mask&1)==False) and
                        (original_kind==1)==(bool(initial&1)==False) and
                        # Both masks compare against the same final packet;
                        # every differing bit needs a changed queue word.
                        not ((initial^current)&~dirty) and
                        (bool(dirty&1) or kind==original_kind) and
                        # A completely unchanged slot has identical initial
                        # and current packet mismatch masks.
                        (dirty!=0 or initial==current) and
                        # If timing words are equal, their zero summaries
                        # must agree; two all-zero tails cannot differ.
                        ((mask&192)!=0 or arg_time_zero==queue_time_zero) and
                        not (arg_time_zero and queue_time_zero and mask&192)):
                    stable=int(dirty==0 and original_kind==1)
                    if legacy:
                        expected=1
                    elif (typ and idle and known and kind==1 and
                          mask!=0 and (mask&63)==0 and original_kind==1 and
                          dirty==0 and initial==mask==current):
                        expected=2
                    else:
                        expected=0
                    if (admission==expected and tail_only==int(expected==2) and
                            same_slot==stable):
                        mismatch,changed,decision=mask,dirty,admission
                        timing,unchanged,visits=tail_only,same_slot,count
                        valid=True
    exit_reason=('timeout' if timed_out else 'zero' if rc==0 else
                 'exception' if rc<0 or rc>=0xC0000000 else 'other')
    tag='V1040_WINDOWS_SUCCESS_ABI' if successful_response else 'V1040_WINDOWS_ABI'
    predecessor='v995' if successful_response else 'v975'
    return (
        f'{tag} exit={exit_reason} {predecessor}_prefix_valid={int(prefix)} '
        f'original_transfer_callsite={int(valid)} mismatch_mask={mismatch} '
        f'queue_changed={changed} admission={decision} timing_only={timing} '
        f'unchanged_slot={unchanged} visits={visits} call_executed=0 boot_verified=0',
        valid,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        prior_diag(line) or bool(DETAIL.fullmatch(line)) or
        bool(HISTORY.fullmatch(line)) or bool(ABI.fullmatch(line)) or
        bool(FAULT.fullmatch(line))
    )


def diagnostic_success(line: bytes) -> bool:
    from windows_success_frontier_v995 import diagnostic as success_diagnostic
    return diagnostic(line) or success_diagnostic(line)
