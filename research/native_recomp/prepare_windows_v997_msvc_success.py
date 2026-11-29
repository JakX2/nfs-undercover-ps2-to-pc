#!/usr/bin/env python3
"""Stage an original-free V997 successful SI frontier C++ fixture for MSVC.

Compose only the public V958 production SI binding with a synthetic CPU and
device model. No original executable, private symbols or generated game code.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from prepare_windows_composed_ack_v971 import stage as stage_ack, HERE

PROBE = 'test_success_frontier_mmio_v997.cpp'
EXPECT = 'synthetic_success_frontier_expectations_v997.h'
PREDECESSOR = 'synthetic_second_ack_expectations_v959.h'
PRIVATE_PREFIX = b'#define UNDERCOVER_V1025_PRIVATE_TRANSFER 1\n'


def stage(dest: Path, host: Path = HERE) -> int:
    if (not isinstance(dest, Path) or not isinstance(host, Path) or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('V997 MSVC original-free host root')
    for name in (PROBE, EXPECT, PREDECESSOR):
        p = host / name
        if p.is_symlink() or not p.is_file() or p.stat().st_size > 4 * 1024 * 1024:
            raise ValueError('V997 MSVC original-free fixture identity')
    count = stage_ack(dest, host)
    private = dest / 'v958_private_second_ack.h'
    probe = dest / 'probe.cpp'
    si = dest / 'wii_si_binding_v512.h'
    if (any(p.is_symlink() or not p.is_file() for p in (private, probe, si)) or
            private.read_bytes() != (host / PREDECESSOR).read_bytes() or
            probe.read_bytes() != (host / 'test_second_ack_mmio_v964.cpp').read_bytes()):
        raise ValueError('V997 MSVC predecessor staging')
    body = si.read_text(encoding='utf-8')
    if (body.count('v958::ack.read(active_->controller_,off,value)') != 1 or
            body.count('v958::ack.write(active_->controller_,*off,value)') != 1 or
            body.count('handoff_second_ack(v958::ack') != 1):
        raise ValueError('V997 MSVC exclusive SI ownership')
    data = (host / EXPECT).read_bytes()
    source = (host / PROBE).read_bytes()
    if (b'UNDERCOVER_V989_PRIVATE_SHARED' not in data or
            b'UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER' not in data or
            b'array<AckCallEdge,8> shared_edges' not in data or
            b'V997_ASSERT' not in source or
            b'callback-corrupt' not in source or
            b'direct-mismatch' not in source):
        raise ValueError('V997 MSVC original-free fixture identity')
    private.write_bytes(PRIVATE_PREFIX + data)
    probe.write_bytes(source)
    return count


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination', type=Path)
    a = p.parse_args()
    try:
        count = stage(a.destination)
    except (OSError, ValueError, UnicodeError):
        print('V997_MSVC_SUCCESS staged=0 original_execution=0')
        return 1
    print(f'V997_MSVC_SUCCESS staged=1 headers={count} synthetic=1 original_execution=0')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
