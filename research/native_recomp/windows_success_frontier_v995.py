#!/usr/bin/env python3
"""Read-only native Windows V995 successful-response branch audit.

Require one continuous V960 -> V989 -> V967 original Windows prefix,
then exactly one bounded original branch frontier. Never execute the call.
This original-free module does not enable any private owner run.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_shared_completion_v993 import (
    inspect as inspect_shared, diagnostic as shared_diagnostic,
    SHARED as SHARED_RESULT,
)
from windows_second_ack_v960 import RESULT as ACK_RESULT
from windows_post_ack_v970 import RESULT as POST_RESULT
from windows_second_time_v975 import RESULT as TIME_RESULT
from windows_second_frontier_v981 import RESULT as TRANSFER_RESULT

CALLBACK_RESULT = re.compile(
    rb'V995_CALLBACK_FRONTIER target_class=([1-4]) aligned=([01]) '
    rb'visits=([1-9][0-9]{0,3}) token_preserved=1 saved_fields=38 '
    rb'call_executed=0 boot_verified=0'
)
FAULT = re.compile(
    rb'V958_ACK_INVALID kind=13 stage=[0-5] reason=[0-5] '
    rb'call_reason=[0-5] visits=[0-9]{1,4}'
)
# V993's existing prefix auditor does not yet know future V995 records.
BEFORE_POST = (
    b'V975_', b'V981_', b'V995_', b'V996_', b'V997_', b'V998_',
    b'V999_', b'V1009_', b'V1014_', b'V1015_', b'V1021_',
    b'V1034_', b'V1037_', b'V1040_', b'V1240_', b'V1247_',
)
# Do not silently filter a known or unknown versioned-stage suffix.
SUFFIX_SCOPED = (b'V', b'WINDOWS_RFI_CONTEXT_JOIN')


def inspect(raw: bytes, rc: int, timed_out: bool = False) -> tuple[str, bool]:
    if (type(raw) is not bytes or len(raw) > MAX_LOG or
            type(rc) is not int or type(timed_out) is not bool):
        raise ValueError('Windows V995 success frontier audit input')
    rows = raw.splitlines()
    hits = [i for i, line in enumerate(rows) if POST_RESULT.fullmatch(line)]
    prefix_valid = verified = False
    branch = admitted = callback_class = visits = 0
    original_time = transfer = callback = 0
    if len(hits) == 1 and not timed_out:
        i = hits[0]
        prefix = rows[:i + 1]
        if not any(row.startswith(BEFORE_POST) for row in prefix):
            # The V993 predecessor accepts exactly two *scoped* records
            # after ACK, but may filter out unscoped host/guest chatter.
            # V995 must prohibit all intervening records in this native
            # successful-response interval, not just versioned markers.
            ack_hits = [j for j, line in enumerate(prefix)
                        if ACK_RESULT.fullmatch(line)]
            if (len(ack_hits) == 1 and len(prefix) == ack_hits[0] + 3 and
                    SHARED_RESULT.fullmatch(prefix[ack_hits[0] + 1])):
                _, prefix_valid = inspect_shared(
                    b'\n'.join(prefix) + b'\n', 0, False
                )
            tail = rows[i + 1:]
            scoped = [line for line in tail if line.startswith(SUFFIX_SCOPED)]
            # The post-ACK success branch is terminal. Unlike the long
            # startup prefix, its suffix cannot contain unrelated host
            # chatter, whitespace records, or another unscoped event.
            if rc == 0 and prefix_valid and tail and tail == scoped:
                if len(scoped) == 1:
                    matched = CALLBACK_RESULT.fullmatch(scoped[0])
                    if matched:
                        cls, aligned, count = map(int, matched.groups())
                        if 1 <= count <= 8192:
                            callback_class, visits = cls, count
                            branch, callback = 6, 1
                            admitted = int(cls == 2 and aligned == 1)
                            verified = True
                elif len(scoped) == 2:
                    t = TIME_RESULT.fullmatch(scoped[0])
                    x = TRANSFER_RESULT.fullmatch(scoped[1])
                    if t and x:
                        typ, idle, queue, known, accepted, count = map(int, x.groups())
                        if (1 <= int(t[1]) <= 8192 and 1 <= count <= 8192 and
                                accepted == int(bool(typ and idle and queue and known))):
                            branch, original_time, transfer = 4, 1, 1
                            admitted, visits = accepted, count
                            verified = True
    reason = ('timeout' if timed_out else 'zero' if rc == 0 else
              'exception' if rc < 0 or rc >= 0xC0000000 else 'other')
    return (
        f'V995_WINDOWS_SUCCESS exit={reason} v993_prefix_valid={int(prefix_valid)} '
        f'original_branch={branch} original_time_return={original_time} '
        f'original_transfer_callsite={transfer} original_callback_frontier={callback} '
        f'admitted={admitted} target_class={callback_class} visits={visits} '
        'call_executed=0 boot_verified=0',
        verified,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        shared_diagnostic(line) or bool(TIME_RESULT.fullmatch(line)) or
        bool(TRANSFER_RESULT.fullmatch(line)) or
        bool(CALLBACK_RESULT.fullmatch(line)) or bool(FAULT.fullmatch(line))
    )
