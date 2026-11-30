#!/usr/bin/env python3
"""Rewrite explicit native stop calls in a generated, ephemeral runtime tree.

Only used in opt-in trace builds. The original host exit code is unchanged.
The private report stays in the owner's temporary launch directory.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re

OLD='std::_Exit('
NEW='NWII_TRACE_EXIT('
OWNER_NEW='NWII_TRACE_EXIT_SITE('
INCLUDE='#include "runtime/call_trace.h"\n'
MAX_SIZE=64*1024*1024
MAX_SITES=20_000


TOKEN=re.compile(r'R"|//|/\*|["\x27]|std::_Exit\(')


def rewrite_native_exits(source:str,owner_sites:bool=False)->tuple[str,int]:
    """Rewrite C++ calls only. Stable ordinals are public-observer-only."""
    if type(owner_sites) is not bool:
        raise ValueError('generated_owner_site_mode')
    sites=[]
    skip_until=0
    for hit in TOKEN.finditer(source):
        at=hit.start()
        if at<skip_until:continue
        token=hit.group()
        if token=='//':
            end=source.find('\n',at+2)
            skip_until=len(source) if end<0 else end+1
        elif token=='/*':
            end=source.find('*/',at+2)
            if end<0:raise ValueError('generated_comment')
            skip_until=end+2
        elif token=='R"':
            opening=source.find('(',at+2,at+20)
            if opening<0:raise ValueError('generated_quote')
            delimiter=source[at+2:opening]
            if len(delimiter)>16 or any(c.isspace() or c in '()\\' for c in delimiter):
                raise ValueError('generated_quote')
            closing=')'+delimiter+'"'
            end=source.find(closing,opening+1)
            if end<0:raise ValueError('generated_quote')
            skip_until=end+len(closing)
        elif token in ('"',"'"):
            i=at+1
            while i<len(source):
                if source[i]=='\\':i+=2
                elif source[i]==token:
                    i+=1
                    break
                else:i+=1
            else:
                raise ValueError('generated_quote')
            skip_until=i
        elif token==OLD:
            if at and (source[at-1].isalnum() or source[at-1]=='_'):
                continue
            sites.append(at)
    if not sites:return source,0
    chunks=[];start=0
    for ordinal,at in enumerate(sites,1):
        replacement=(OWNER_NEW+str(ordinal)+',' if owner_sites else NEW)
        chunks.extend((source[start:at],replacement))
        start=at+len(OLD)
    chunks.append(source[start:])
    return ''.join(chunks),len(sites)


def sources(generated:Path)->tuple[Path,...]:
    if generated.is_symlink() or not generated.is_dir():
        raise ValueError('generated_root')
    runtime=generated/'nWiiRuntime'
    if (runtime/'src').is_dir() and (runtime/'include/runtime/call_trace.h').is_file():
        native_runtime=runtime
    elif (runtime/'nWiiRuntime/src').is_dir() and (runtime/'nWiiRuntime/include/runtime/call_trace.h').is_file():
        native_runtime=runtime/'nWiiRuntime'
    else:
        raise ValueError('generated_runtime')
    source_dir=native_runtime/'src'
    include_dir=native_runtime/'include'
    if any(p.is_symlink() for p in (native_runtime,source_dir,include_dir)):
        raise ValueError('generated_runtime')
    tracer=include_dir/'runtime/call_trace.h'
    shards=sorted(generated.glob('output_*.cpp'))
    main=generated/'main_output.cpp'
    if not shards or not main.is_file():
        raise ValueError('generated_shards')
    # Most owner-original early refusal paths are inline C++ headers, not
    # .cpp implementations. Excluding call_trace.h itself is mandatory:
    # rewriting its own std::_Exit would recursively call the trace wrapper.
    headers=[p for p in sorted(include_dir.rglob('*.h')) if p!=tracer]
    sources=sorted(source_dir.rglob('*.cpp'))
    return tuple(shards+[main]+sources+headers)


def install(generated:Path,require_owner:bool=False)->int:
    if type(require_owner) is not bool:raise ValueError('generated_owner_observer')
    files=sources(generated)
    owners=[p for p in files if p.name=='wii_second_ack_live_v958.h']
    if require_owner and len(owners)!=1:
        raise ValueError('generated_owner_observer')
    changes={}
    found=0
    for path in files:
        if path.is_symlink() or not path.is_file() or path.stat().st_size>MAX_SIZE:
            raise ValueError('generated_source')
        old=path.read_text(encoding='utf-8')
        if OLD not in old:continue
        if NEW in old or OWNER_NEW in old:raise ValueError('generated_partial')
        new,count=rewrite_native_exits(old,owner_sites=path in owners)
        if not count:continue
        found+=count
        if found>MAX_SITES:raise ValueError('generated_sites')
        # Inject the include directly into the affected file instead of
        # globally changing unrelated translator/runtime code.
        if INCLUDE not in old:
            new=INCLUDE+new
        changes[path]=(new,count)
    if not found:raise ValueError('generated_sites')
    if require_owner:
        # The real post-alarm/ACK observer exits are inline C++ in this
        # exact owner header. A .cpp-only patch must never be treated as a
        # working private call trace, even if other exit sites were patched.
        observer=owners[0]
        if observer not in changes or not changes[observer][1]:
            raise ValueError('generated_owner_observer')
        instrumented=changes[observer][0]
        if OWNER_NEW not in instrumented or rewrite_native_exits(instrumented)[1]:
            raise ValueError('generated_owner_observer')
    # Preflight all destination files before modifying even one file.
    for path,(data,count) in changes.items():
        original=path.read_text(encoding='utf-8')
        marker=OWNER_NEW if path in owners else NEW
        if data.count(marker)!=original.count(marker)+count:
            raise ValueError('generated_result')
    for path,(data,_) in changes.items():
        path.write_text(data,encoding='utf-8')
    return found


def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('generated',type=Path)
    ap.add_argument('--require-owner-observer',action='store_true')
    args=ap.parse_args()
    try:count=install(args.generated,require_owner=args.require_owner_observer)
    except (OSError,ValueError,UnicodeError):
        print('NATIVE_TRACE_EXIT_PATCH installed=0 reason=source_contract')
        return 1
    print('NATIVE_TRACE_EXIT_PATCH installed=1 site_count='+str(count))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
