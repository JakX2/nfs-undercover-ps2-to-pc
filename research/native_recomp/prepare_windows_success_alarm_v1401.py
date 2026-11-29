#!/usr/bin/env python3
"""Stage private original V1401 successful Windows SI alarm, never execute it."""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_third_v1400 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    preflight as preflight_third, install as install_third,
)
from prepare_v786_alarm_return import render as render_alarm
from prepare_v789_alarm_suffix import (
    expectations as callback_expectations, patch_private as append_callback,
)
from prepare_v1048_third_alarm import install as install_alarm

THIRD_MODE='#define UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD 1\n'
ALARM_MODE='#define UNDERCOVER_V1048_PRIVATE_THIRD_ALARM 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_third(root,host)
    public=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    if ('UNDERCOVER_V1048_PRIVATE_THIRD_ALARM' not in public or
            'UNDERCOVER_V1048_THIRD_ALARM' not in public or
            'third_alarm.start(c,pc,third_alarm_suffix,next_device)' not in public):
        raise ValueError('Windows V1401 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    target=directory/'v786_private_alarm.h'
    if (directory.is_symlink() or not directory.is_dir() or target.exists() or
            target.is_symlink()):
        raise ValueError('Windows V1401 alarm identity destination')


def stage_alarm_identity(dol: bytes, elf: bytes, root: Path) -> Path:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    target=directory/'v786_private_alarm.h'
    if (directory.is_symlink() or not directory.is_dir() or
            target.exists() or target.is_symlink() or private.is_symlink() or
            not private.is_file()):
        raise ValueError('Windows V1401 alarm identity destination')
    flags=private.read_text(encoding='utf-8')
    if (flags.count(THIRD_MODE)!=1 or
            flags.count('#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n')!=1 or
            flags.count('#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n')!=1 or
            ALARM_MODE in flags):
        raise ValueError('Windows V1401 third identity')
    # Both original-code extractors validate function extents and call sites.
    base=render_alarm(dol,elf)[-1]
    callback=callback_expectations(dol,elf)
    expected=append_callback(base,*callback)
    if not expected.startswith('#pragma once\n') or len(expected)>1024*1024:
        raise ValueError('Windows V1401 alarm identity')
    try:
        with target.open('xb',encoding='utf-8',newline='\n') as f:
            if f.write(expected)!=len(expected):
                raise ValueError('Windows V1401 alarm identity')
        if target.read_text(encoding='utf-8')!=expected:
            raise ValueError('Windows V1401 alarm identity')
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return target


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1401 original input size')
    preflight(root,host)
    install_third(dol,elf,root,host)
    identity=stage_alarm_identity(dol,elf,root)
    try:
        install_alarm(dol,elf,root,host)
    except Exception:
        # V1048 validates all original labels before writing edited code.
        identity.unlink(missing_ok=True)
        raise


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1401 source contract','Windows V1401 alarm identity destination',
    'Windows V1401 third identity','Windows V1401 alarm identity',
    'Windows V1401 original input size','third alarm label',
    'third alarm tick','third alarm duplicate hook','third alarm hook seam',
    'third alarm shared hook','third alarm handoff hook','third alarm suffix geometry',
    'third alarm destination','third alarm identity','third alarm mode',
    'third alarm tree','third alarm owner','third alarm coverage',
    'third alarm header seam','callback sites','callback extent','private header',
})


def public_reason(exc: BaseException) -> str:
    v=str(exc)
    return v.lower().replace(' ','_') if v in PUBLIC_REFUSALS else 'other'


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V1401_WINDOWS_SUCCESS_ALARM_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1401_WINDOWS_SUCCESS_ALARM_ROUTE installed=1 original_alarm_edges=11 '
          'prior_original_transfer=1 alarm_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
