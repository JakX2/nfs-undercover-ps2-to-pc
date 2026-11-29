#!/usr/bin/env python3
"""Stage private original V1402 Windows success → alarm → callback prefix.

Default-off installer only: reuse exact V1401 original prerequisites, then
the existing V1097 original-code callback label/indirect-branch verifier.
Never create a game-code fragment or publish a private source witness here.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_alarm_v1401 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    preflight as preflight_alarm, install as install_alarm,
)
from prepare_v1097_after_alarm import install as install_callback

THIRD_MODE='#define UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD 1\n'
ALARM_MODE='#define UNDERCOVER_V1048_PRIVATE_THIRD_ALARM 1\n'
CALLBACK_MODE='#define UNDERCOVER_V1095_PRIVATE_AFTER_ALARM 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_alarm(root,host)
    public=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1095_PRIVATE_AFTER_ALARM',
                   'V1095_AFTER_ALARM_PREFIX',
                   'third_postalarm_enabled()'):
        if needle not in public:
            raise ValueError('Windows V1402 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    # These are earlier Windows V807 callback compiler-save prerequisites.
    # Do not silently manufacture original instruction words here.
    prerequisites=('v807_private_callback_prefix.h',
                   'wii_callback_prefix_v800.h')
    if directory.is_symlink() or not directory.is_dir() or any(
            (directory/name).is_symlink() or
            not (directory/name).is_file() or
            (directory/name).stat().st_size>1024*1024
            for name in prerequisites):
        raise ValueError('Windows V1402 callback predecessor')


def validate_alarm_mode(root: Path) -> None:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    if (directory.is_symlink() or private.is_symlink() or
            not private.is_file() or private.stat().st_size>1024*1024):
        raise ValueError('Windows V1402 private identity')
    flags=private.read_text(encoding='utf-8')
    if (flags.count(THIRD_MODE)!=1 or flags.count(ALARM_MODE)!=1 or
            flags.count('#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n')!=1 or
            flags.count('#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n')!=1 or
            CALLBACK_MODE in flags):
        raise ValueError('Windows V1402 private identity')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1402 original input size')
    preflight(root,host)
    install_alarm(dol,elf,root,host)
    validate_alarm_mode(root)
    install_callback(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1402 source contract','Windows V1402 callback predecessor',
    'Windows V1402 private identity','Windows V1402 original input size',
    'postalarm label','postalarm tick','postalarm duplicate','postalarm hook',
    'postalarm geometry','postalarm destination','postalarm identity',
    'postalarm mode','postalarm callback identity','postalarm tree',
    'postalarm owner','postalarm coverage',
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
        print('V1402_WINDOWS_SUCCESS_CALLBACK_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1402_WINDOWS_SUCCESS_CALLBACK_ROUTE installed=1 '
          'original_alarm_predecessor=1 original_callback_identity=1 '
          'execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
