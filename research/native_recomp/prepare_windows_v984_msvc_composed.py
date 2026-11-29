#!/usr/bin/env python3
"""Stage the existing V984 full SI time/frontier synthetic C++ for native MSVC.

This stages only public source and a synthetic CPU. It never accepts a Wii
executable or private translated instruction fragments. The SI binding is
the production V524/V529/V672/V777/V958 public patch composition.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from prepare_windows_composed_ack_v971 import stage as stage_ack, HERE

PROBE='test_second_frontier_mmio_v984.cpp'
EXPECT='synthetic_second_frontier_expectations_v984.h'
PREDECESSOR='synthetic_second_ack_expectations_v959.h'

def stage(dest:Path,host:Path=HERE)->int:
    if (not isinstance(dest,Path) or not isinstance(host,Path) or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('V984 MSVC original-free host root')
    for name in (PROBE,EXPECT,PREDECESSOR):
        p=host/name
        if p.is_symlink() or not p.is_file() or p.stat().st_size>4*1024*1024:
            raise ValueError('V984 MSVC original-free fixture identity')
    count=stage_ack(dest,host)
    ack=dest/'v958_private_second_ack.h'
    probe=dest/'probe.cpp'
    hdr=dest/'wii_si_binding_v512.h'
    if (any(p.is_symlink() or not p.is_file() for p in (ack,probe,hdr)) or
            ack.read_bytes()!=(host/PREDECESSOR).read_bytes() or
            probe.read_bytes()!=(host/'test_second_ack_mmio_v964.cpp').read_bytes()):
        raise ValueError('V984 MSVC predecessor staging')
    si=hdr.read_text(encoding='utf-8')
    if (si.count('v958::ack.read(active_->controller_,off,value)')!=1 or
            si.count('v958::ack.write(active_->controller_,*off,value)')!=1 or
            si.count('handoff_second_ack(v958::ack')!=1):
        raise ValueError('V984 MSVC exclusive SI ownership')
    data=(host/EXPECT).read_bytes()
    source=(host/PROBE).read_bytes()
    if (b'UNDERCOVER_V975_PRIVATE_TIME' not in data or
            b'UNDERCOVER_V981_PRIVATE_FRONTIER' not in data or
            b'v958::frontier_enabled()' not in source or
            b'v958::transfer_branch' not in source or
            b'V984_ASSERT' not in source):
        raise ValueError('V984 MSVC original-free fixture identity')
    ack.write_bytes(data)
    probe.write_bytes(source)
    return count

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    a=p.parse_args()
    try:
        count=stage(a.destination)
    except (OSError,ValueError,UnicodeError):
        print('V984_MSVC_COMPOSED staged=0 original_execution=0')
        return 1
    print(f'V984_MSVC_COMPOSED staged=1 headers={count} synthetic=1 original_execution=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
