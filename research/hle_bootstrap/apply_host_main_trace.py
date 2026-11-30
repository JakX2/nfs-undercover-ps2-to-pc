#!/usr/bin/env python3
"""Opt-in native host-main trace activation before guest CPU thread startup.

When main() exits before the first translated PPC function, a scope-only
trace is absent. Register the bounded tracer's normal-exit snapshot at the
start of the native host main. No guest code or addresses are embedded.
"""
from __future__ import annotations

import argparse
from pathlib import Path

MAIN=('int main(int argc, char **argv) {\n'
      '#ifdef _WIN32\n'
      '  SDL_SetMainReady();\n'
      '#endif')
INCLUDE='#include "runtime/call_trace.h"\n'
ACTIVATE=(
    '\n#if defined(NWII_CALL_TRACE) && NWII_CALL_TRACE == 1\n'
    '  (void)::undercover::native_trace::enabled();\n'
    '#endif')


def install(generated:Path)->None:
    if generated.is_symlink() or not generated.is_dir():
        raise ValueError('host_main_root')
    runtime=generated/'nWiiRuntime'
    source=runtime/'src/core/main.cpp'
    tracer=runtime/'include/runtime/call_trace.h'
    if (runtime.is_symlink() or source.is_symlink() or tracer.is_symlink()
            or not source.is_file() or not tracer.is_file()
            or source.stat().st_size>1024*1024
            or not 1000<tracer.stat().st_size<128*1024):
        raise ValueError('host_main_layout')
    before=source.read_text(encoding='utf-8')
    if before.count(MAIN)!=1 or INCLUDE in before or ACTIVATE in before:
        raise ValueError('host_main_seam')
    # One write after full preflight. This is never applied to normal builds.
    source.write_text(INCLUDE+before.replace(MAIN,MAIN+ACTIVATE,1),
                      encoding='utf-8')


def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('generated',type=Path)
    args=ap.parse_args()
    try:install(args.generated)
    except (OSError,ValueError,UnicodeError):
        print('NATIVE_TRACE_HOST_MAIN installed=0 reason=source_contract')
        return 1
    print('NATIVE_TRACE_HOST_MAIN installed=1 original_execution=0')
    return 0


if __name__=='__main__':raise SystemExit(main())
