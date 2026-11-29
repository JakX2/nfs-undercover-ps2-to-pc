#!/usr/bin/env python3
"""Stage the authentic V995 successful branch guards in a private Windows image.

The owner DOL/ELF is authenticated by existing preflight; this only composes
previously implemented read-only branch witnesses.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_shared_completion_v993 import (
    HERE, PUBLIC_REFUSALS as SHARED_REFUSALS, preflight as preflight_shared,
)
from prepare_windows_second_frontier_v981 import (
    PUBLIC_REFUSALS as FRONTIER_REFUSALS, preflight as preflight_frontier,
)
from prepare_v975_second_time import install as linux_install


def preflight(root: Path, host: Path = HERE) -> None:
    # Validate both paths on the same untouched V960 predecessor.
    preflight_shared(root, host)
    preflight_frontier(root, host)
    public = (host / 'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    if ('UNDERCOVER_V995_SUCCESS_FRONTIER' not in public or
            'V995_CALLBACK_FRONTIER target_class=' not in public or
            'stop_before_indirect(c,pc,w)' not in public):
        raise ValueError('Windows V995 public success observer')


def install(dol: bytes, elf: bytes, root: Path, host: Path = HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol) > MAX_DOL or len(elf) > 64 * 1024 * 1024):
        raise ValueError('Windows V995 original input size')
    preflight(root, host)
    # The existing original-code-authenticating installer verifies the
    # callback and fourth-transfer geometry before touching translated code.
    linux_install(dol, elf, root, True, True, True)


PUBLIC_REFUSALS = frozenset(SHARED_REFUSALS | FRONTIER_REFUSALS | {
    'Windows V995 public success observer',
    'Windows V995 original input size',
    'success frontier mode',
    'success callback geometry',
    'success callback identity',
})


def public_reason(exc: BaseException) -> str:
    value = str(exc)
    return (value.lower().replace(' ', '_').replace('-', '_').replace('/', '_')
            if value in PUBLIC_REFUSALS else 'other')


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol', type=Path)
    p.add_argument('elf', type=Path)
    p.add_argument('generated', type=Path)
    a = p.parse_args()
    try:
        install(a.dol.read_bytes(), a.elf.read_bytes(), a.generated, HERE)
    except (OSError, ValueError, UnicodeError, IndexError, KeyError, struct.error) as exc:
        print('V995_WINDOWS_SUCCESS_ROUTE installed=0 reason=' + public_reason(exc))
        return 1
    print('V995_WINDOWS_SUCCESS_ROUTE installed=1 original_edges=8 '
          'branch_count=2 call_executed=0 boot_verified=0')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
