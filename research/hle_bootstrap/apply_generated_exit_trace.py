#!/usr/bin/env python3
"""Rewrite explicit native stop calls in a generated, ephemeral runtime tree.

Only used in opt-in trace builds. The original host exit code is unchanged.
The private report stays in the owner's temporary launch directory.
"""
from __future__ import annotations

import argparse
from pathlib import Path

OLD='std::_Exit('
NEW='NWII_TRACE_EXIT('
INCLUDE='#include "runtime/call_trace.h"\n'
MAX_SIZE=64*1024*1024
MAX_SITES=20_000


def sources(generated:Path)->tuple[Path,...]:
    if generated.is_symlink() or not generated.is_dir():
        raise ValueError('generated_root')
    runtime=generated/'nWiiRuntime'
    if (runtime/'src').is_dir() and (runtime/'include/runtime/call_trace.h').is_file():
        source_dir=runtime/'src'
    elif (runtime/'nWiiRuntime/src').is_dir() and (runtime/'nWiiRuntime/include/runtime/call_trace.h').is_file():
        source_dir=runtime/'nWiiRuntime/src'
    else:
        raise ValueError('generated_runtime')
    shards=sorted(generated.glob('output_*.cpp'))
    main=generated/'main_output.cpp'
    if not shards or not main.is_file():
        raise ValueError('generated_shards')
    return tuple(shards+[main]+sorted(source_dir.rglob('*.cpp')))


def install(generated:Path)->int:
    files=sources(generated)
    changes={}
    found=0
    for path in files:
        if path.is_symlink() or not path.is_file() or path.stat().st_size>MAX_SIZE:
            raise ValueError('generated_source')
        old=path.read_text(encoding='utf-8')
        if OLD not in old:continue
        if NEW in old:raise ValueError('generated_partial')
        count=old.count(OLD)
        found+=count
        if found>MAX_SITES:raise ValueError('generated_sites')
        # Inject the include directly into the affected file instead of
        # globally changing unrelated translator/runtime code.
        new=old.replace(OLD,NEW)
        if INCLUDE not in old:
            new=INCLUDE+new
        changes[path]=new
    if not found:raise ValueError('generated_sites')
    # Preflight all destination files before modifying even one file.
    for path,data in changes.items():
        if OLD in data or data.count(NEW)!=path.read_text(encoding='utf-8').count(OLD):
            raise ValueError('generated_result')
    for path,data in changes.items():
        path.write_text(data,encoding='utf-8')
    return found


def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('generated',type=Path)
    args=ap.parse_args()
    try:count=install(args.generated)
    except (OSError,ValueError,UnicodeError):
        print('NATIVE_TRACE_EXIT_PATCH installed=0 reason=source_contract')
        return 1
    print('NATIVE_TRACE_EXIT_PATCH installed=1 site_count='+str(count))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
