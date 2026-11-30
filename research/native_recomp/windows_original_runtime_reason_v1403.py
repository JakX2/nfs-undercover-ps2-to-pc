#!/usr/bin/env python3
"""Read-only, original-free host dispatcher observations on failed V1403 runs.

The signatures are public NWiiRecomp output text; exit code 126 is a source-defined\npossible observer-refusal indicator. They are advisory because
an unknown dispatch can subsequently fall back successfully. Never print
private guest addresses, instruction data, host paths or raw output.
"""
from __future__ import annotations

from windows_startup_scope_v434 import MAX_LOG

UNKNOWN=b'UNKNOWN DISPATCH TO 0x'
NULL_PC=b'[run_game] PC=0 (branch to NULL)'


def observe(raw:bytes,rc:int)->str:
    if type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int:
        raise ValueError('Windows V1403 host-observation input')
    rows=raw.splitlines()
    unknown=any(row.startswith(UNKNOWN) for row in rows)
    null_pc=any(row.startswith(NULL_PC) for row in rows)
    return ('V1403_WINDOWS_HOST_OBSERVATIONS '
            f'unknown_dispatch_seen={int(unknown)} '
            f'null_pc_seen={int(null_pc)} '
            f'exit_126_seen={int(rc==126)} '
            'boot_verified=0')


# Presence-only lifecycle observations from the pinned public NWiiRuntime.
# They are advisory: a missing line is not proof that guest code never ran.
SECTION=b'[Loader] Loading section at 0x'
CPU_START=b'[Thread] CPU Core started. pc=0x'
CPU_EXIT=b'[Thread] CPU Core exited: shutdown requested'
CPU_CRASH=b'[Thread] CPU Core CRASHED (jumped to 0). Final PC: 0x'


def lifecycle(raw:bytes,rc:int)->str:
    """Classify public host milestones without exposing section/guest addresses."""
    if type(raw) is not bytes or len(raw)>MAX_LOG or type(rc) is not int:
        raise ValueError('Windows V1403 host-lifecycle input')
    rows=raw.splitlines()
    markers=(SECTION,CPU_START,CPU_EXIT,CPU_CRASH)
    observed=tuple(int(any(row.startswith(prefix) for row in rows))
                   for prefix in markers)
    return ('V1403_WINDOWS_HOST_LIFECYCLE '
            f'section_seen={observed[0]} cpu_started={observed[1]} '
            f'cpu_exited={observed[2]} cpu_crashed={observed[3]} '
            'boot_verified=0')
