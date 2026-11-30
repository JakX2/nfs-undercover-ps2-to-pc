#!/usr/bin/env python3
"""Opt-in, redacted duration telemetry for the existing private Windows build.

It does not cache, reuse, skip, alter, or execute any game-code operation.
Compilation and linking are *one* existing CMake/MSBuild invocation and
therefore deliberately share one timer until individually measured later.
"""
from __future__ import annotations

import os
import time

# Only public, fixed identifiers, never original paths, symbols or images.
TIMED_STAGES=frozenset((
    'translator_config', 'translator_build', 'translation',
    'startup_observer', 'native_config', 'native_build', 'native_execution',
))
OUTCOMES=frozenset(('passed','failed','timeout','exception'))
MAX_ELAPSED_MS=9_000_000


def begin(stage: str) -> int | None:
    """Return a monotonic timestamp only for the explicit private opt-in."""
    if type(stage) is not str or stage not in TIMED_STAGES:
        return None
    if os.environ.get('UNDERCOVER_PRIVATE_BUILD_TIMING') != '1':
        return None
    return time.perf_counter_ns()


def finish(stage: str, started: int | None, result: str) -> None:
    """Emit one bounded record, even on an exception; no private data."""
    if started is None:
        return
    if (type(stage) is not str or stage not in TIMED_STAGES or
            type(started) is not int or type(result) is not str or
            result not in OUTCOMES):
        raise ValueError('private_timing_contract')
    elapsed_ns=time.perf_counter_ns()-started
    elapsed_ms=max(0,min(MAX_ELAPSED_MS,elapsed_ns//1_000_000))
    print(f'V426_WINDOWS_DURATION stage={stage} elapsed_ms={elapsed_ms} '
          f'outcome={result} boot_verified=0',flush=True)


def outcome(rc: int, timed_out: bool=False) -> str:
    """An exit code of 124 is not an authoritative timeout witness."""
    if type(rc) is not int or type(timed_out) is not bool:
        raise ValueError('private_timing_status')
    if timed_out:
        return 'timeout'
    return 'passed' if rc==0 else 'failed'
