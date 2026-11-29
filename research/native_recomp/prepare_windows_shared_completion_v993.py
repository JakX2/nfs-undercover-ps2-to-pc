#!/usr/bin/env python3
"""Stage the authentic successful second-completion shared time edge on Windows.

Original DOL/ELF words and the extra completion->time direct edge are checked
privately by the existing V988/V975 installer. This is an opt-in source
preflight, not original code execution or an alternate MMIO implementation.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_second_time_v975 import (
    HERE, PUBLIC_REFUSALS as PREDECESSOR_REFUSALS,
    preflight as preflight_time,
)
from prepare_v975_second_time import install as linux_install


def preflight(root: Path, host: Path) -> None:
    preflight_time(root, host)
    private = (root / 'nWiiRuntime/include/undercover/v958_private_second_ack.h').read_text(encoding='utf-8')
    public = (host / 'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    if ('UNDERCOVER_V989_PRIVATE_SHARED' in private or
            'shared_edges' in private or 'completion_time_call' in private):
        raise ValueError('Windows V993 predecessor already shared')
    if ('if(shared_enabled())' not in public or
            'calls.begin(c,time_spans,shared_edges,msr_sites)' not in public or
            'V989_SHARED_TIME_RESULT original_time=1' not in public):
        raise ValueError('Windows V993 public shared runtime')


def install(dol: bytes, elf: bytes, root: Path, host: Path = HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol) > MAX_DOL or len(elf) > 64 * 1024 * 1024):
        raise ValueError('Windows V993 original input size')
    preflight(root, host)
    # Admit the eighth, independently authenticated completion->time edge.
    # Do not admit V975's later handler time return or the V981 transfer call.
    linux_install(dol, elf, root, False, True, False)


PUBLIC_REFUSALS = frozenset(PREDECESSOR_REFUSALS | {
    'Windows V993 predecessor already shared',
    'Windows V993 public shared runtime',
    'Windows V993 original input size',
    'shared time geometry',
    'shared time body',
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
        print('V993_WINDOWS_SHARED_ROUTE installed=0 reason=' + public_reason(exc))
        return 1
    print('V993_WINDOWS_SHARED_ROUTE installed=1 original_edges=8 execution=0 boot_verified=0')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
