#!/usr/bin/env python3
"""Strict native Windows successful second-completion shared-time audit.

Original V960 W1C, authenticated V989 shared time, and the original V967
helper return must all come from one continuous Windows process. Never
promote a synthetic witness to original gameplay or boot.
"""
from __future__ import annotations

import re
from windows_startup_scope_v434 import MAX_LOG
from windows_second_ack_v960 import (
    inspect as inspect_ack, diagnostic as ack_diagnostic,
    RESULT as ACK_RESULT,
)
from windows_post_ack_v970 import RESULT as POST_RESULT, SEAM

SHARED = re.compile(
    rb'V989_SHARED_TIME_RESULT original_time=1 leaves=3 unchanged_msr=2 '
    rb'visits=([1-9][0-9]{0,3}) token_preserved=1 saved_fields=38 '
    rb'boot_verified=0'
)
FAULT = re.compile(
    rb'V958_ACK_INVALID kind=(?:[1-9]|1[0-2]) stage=[0-5] '
    rb'reason=[0-5] call_reason=[0-5] visits=[0-9]{1,4}'
)
REFUSAL = re.compile(
    rb'V989_SHARED_REFUSAL guard=[01] frame=[01] depth=[0-8] visits=[0-9]{1,4}'
)
DETAIL = re.compile(
    rb'V989_SHARED_DETAIL phase=[1-3] depth=[0-8] '
    rb'started=[01] seen=[01] post=[01] held=[01] '
    rb'entries=[0-9]{1,4} returns=[0-9]{1,4} '
    rb'msr=[0-9]{1,4} visits=[0-9]{1,4}'
)
PREDICATES = re.compile(
    rb'V989_SHARED_PREDICATES edge_ok=[01] msr_ok=[01] progress_ok=[01] '
    rb'edge_bits=(?:[0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5]) '
    rb'msr_bits=[0-3]'
)
PRELUDE = re.compile(
    rb'V989_SHARED_PRELUDE prior_class=[012] leaf_ok=[01] msr_ok=[01] extra_edge=[01]'
)
# The V960 prefix auditor cannot anticipate later-stage SI namespaces.
# V993 must reject these records both before ACK and throughout its
# two-marker shared-time/return suffix, not silently filter them out.
FUTURE_STAGE = (
    b'V1015_', b'V1021_', b'V1034_', b'V1037_', b'V1040_',
    b'V1240_', b'V1247_',
)
BEFORE_ACK = (
    b'V989_', b'V993_', b'V967_', b'V970_', b'V975_', b'V981_', b'V960_',
    *FUTURE_STAGE,
)
SCOPED = (
    b'V989_', b'V993_', b'V967_', b'V970_', b'V975_', b'V981_', b'V960_',
    b'V958_', b'V951_', b'V939_', b'V932_', b'V922_',
    b'WINDOWS_RFI_CONTEXT_JOIN', *FUTURE_STAGE,
)


def inspect(raw: bytes, rc: int, timed_out: bool = False) -> tuple[str, bool]:
    if (type(raw) is not bytes or len(raw) > MAX_LOG or
            type(rc) is not int or type(timed_out) is not bool):
        raise ValueError('Windows shared completion audit input')
    rows = raw.splitlines()
    hits = [i for i, line in enumerate(rows) if ACK_RESULT.fullmatch(line)]
    prefix_valid = verified = False
    shared_visits = post_visits = 0
    if len(hits) == 1 and not timed_out:
        i = hits[0]
        if not any(line.startswith(BEFORE_ACK) for line in rows[:i + 1]):
            _, prefix_valid = inspect_ack(b'\n'.join(rows[:i + 1]) + b'\n', 0, False)
            tail = rows[i + 1:]
            scoped = [line for line in tail if line.startswith(SCOPED)]
            if (rc == 0 and prefix_valid and len(scoped) == 2 and
                    tail and tail[-1] == scoped[-1]):
                shared = SHARED.fullmatch(scoped[0])
                post = POST_RESULT.fullmatch(scoped[1])
                if shared and post:
                    sv, pv = int(shared[1]), int(post[1])
                    if 1 <= sv < pv <= 8192:
                        shared_visits, post_visits = sv, pv
                        verified = True
    reason = ('timeout' if timed_out else 'zero' if rc == 0 else
              'exception' if rc < 0 or rc >= 0xC0000000 else 'other')
    return (
        f'V993_WINDOWS_SHARED exit={reason} v960_prefix_valid={int(prefix_valid)} '
        f'original_shared_time={int(verified)} original_helper_return={int(verified)} '
        f'original_leaves={3 * int(verified)} unchanged_msr={2 * int(verified)} '
        f'saved_fields={38 * int(verified)} token_preserved={int(verified)} '
        f'shared_visits={shared_visits} helper_visits={post_visits} '
        'handler_instruction_executed=0 boot_verified=0',
        verified,
    )


def diagnostic(line: bytes) -> bool:
    return type(line) is bytes and (
        ack_diagnostic(line) or bool(SHARED.fullmatch(line)) or
        bool(POST_RESULT.fullmatch(line)) or bool(FAULT.fullmatch(line)) or
        bool(SEAM.fullmatch(line)) or bool(REFUSAL.fullmatch(line)) or
        bool(DETAIL.fullmatch(line)) or bool(PREDICATES.fullmatch(line)) or
        bool(PRELUDE.fullmatch(line))
    )
