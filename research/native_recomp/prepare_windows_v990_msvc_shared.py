#!/usr/bin/env python3
"""Stage the genuine public V990 shared-time C++ fixture for native MSVC.

Reuses the original-free V971 SI ownership composition. Only synthetic
CPU/MMIO fixtures are copied, never Wii original executables or source.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from prepare_windows_composed_ack_v971 import stage as stage_ack, HERE

PROBE = 'test_shared_completion_mmio_v990.cpp'
EXPECT = 'synthetic_shared_completion_expectations_v990.h'
PREDECESSOR = 'synthetic_second_ack_expectations_v959.h'


def stage(dest: Path, host: Path = HERE) -> int:
    if (not isinstance(dest, Path) or not isinstance(host, Path) or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('V990 MSVC original-free host root')
    for name in (PROBE, EXPECT, PREDECESSOR):
        p = host / name
        if p.is_symlink() or not p.is_file() or p.stat().st_size > 4 * 1024 * 1024:
            raise ValueError('V990 MSVC original-free fixture identity')
    count = stage_ack(dest, host)
    private = dest / 'v958_private_second_ack.h'
    probe = dest / 'probe.cpp'
    si = dest / 'wii_si_binding_v512.h'
    if (any(p.is_symlink() or not p.is_file() for p in (private, probe, si)) or
            private.read_bytes() != (host / PREDECESSOR).read_bytes() or
            probe.read_bytes() != (host / 'test_second_ack_mmio_v964.cpp').read_bytes()):
        raise ValueError('V990 MSVC predecessor staging')
    body = si.read_text(encoding='utf-8')
    if (body.count('v958::ack.read(active_->controller_,off,value)') != 1 or
            body.count('v958::ack.write(active_->controller_,*off,value)') != 1 or
            body.count('handoff_second_ack(v958::ack') != 1):
        raise ValueError('V990 MSVC exclusive SI ownership')
    data = (host / EXPECT).read_bytes()
    source = (host / PROBE).read_bytes()
    if (b'UNDERCOVER_V989_PRIVATE_SHARED' not in data or
            b'array<AckCallEdge,8> shared_edges' not in data or
            b'V989_SHARED_TIME_RESULT' not in source or
            b'V990_ASSERT' not in source or
            b'repeat-restore' not in source):
        raise ValueError('V990 MSVC original-free fixture identity')
    private.write_bytes(data)
    probe.write_bytes(source)
    return count


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination', type=Path)
    a = p.parse_args()
    try:
        count = stage(a.destination)
    except (OSError, ValueError, UnicodeError):
        print('V990_MSVC_SHARED staged=0 original_execution=0')
        return 1
    print(f'V990_MSVC_SHARED staged=1 headers={count} synthetic=1 original_execution=0')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
