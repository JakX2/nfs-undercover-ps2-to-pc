#!/usr/bin/env python3
"""Stage private original Windows V1421 wireless SRAM setter and unlock return.

Compose original V1420 post-time wireless callsite identity with the existing
V1119 original PPC wireless wrapper/return verifier. This is staging only:
no original executable, translated game code or guest instruction is run.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_frontier_v1420 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    THIRD_MODE, ALARM_MODE, CALLBACK_MODE, TIME_MODE, FRONTIER_MODE,
    THIRD_ROUTE, GATE,
    preflight as preflight_frontier, install as install_frontier,
)
from prepare_v1119_postalarm_wireless import install as install_wireless

WIRELESS_MODE='#define UNDERCOVER_V1118_PRIVATE_POSTALARM_WIRELESS 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_frontier(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1118_PRIVATE_POSTALARM_WIRELESS',
                   'V1118_POSTALARM_WIRELESS_RETURN',
                   'third_postalarm_wireless_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1421 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    # These three headers are staged by the legacy Windows transfer plan.
    # V1047 is created later by the chained V1403 installer, so it must
    # not be required until the V1420 return path has been installed.
    headers=('v847_private_wireless_wrapper.h',
             'wii_wireless_wrapper_v844.h',
             'v831_private_callback_frontier.h')
    if directory.is_symlink() or not directory.is_dir() or any(
            (directory/name).is_symlink() or
            not (directory/name).is_file() or
            (directory/name).stat().st_size>1024*1024
            for name in headers):
        raise ValueError('Windows V1421 wireless predecessor')


def validate_frontier(root: Path, host: Path=HERE) -> None:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    if (directory.is_symlink() or not directory.is_dir() or
            private.is_symlink() or not private.is_file() or
            private.stat().st_size>1024*1024):
        raise ValueError('Windows V1421 private identity')
    content=private.read_text(encoding='utf-8')
    prerequisites=(THIRD_ROUTE,GATE,THIRD_MODE,ALARM_MODE,
                   CALLBACK_MODE,TIME_MODE,FRONTIER_MODE)
    if any(content.count(flag)!=1 for flag in prerequisites) or WIRELESS_MODE in content:
        raise ValueError('Windows V1421 private identity')
    witness=directory/'wii_third_alarm_suffix_v1047.h'
    reference=host/'wii_third_alarm_suffix_v1047.h'
    if (witness.is_symlink() or not witness.is_file() or
            witness.stat().st_size>1024*1024 or reference.is_symlink() or
            not reference.is_file() or
            witness.read_bytes()!=reference.read_bytes()):
        raise ValueError('Windows V1421 wireless predecessor')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1421 original input size')
    preflight(root,host)
    install_frontier(dol,elf,root,host)
    validate_frontier(root,host)
    install_wireless(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1421 source contract','Windows V1421 wireless predecessor',
    'Windows V1421 private identity','Windows V1421 original input size',
    'postalarm wireless geometry','postalarm wireless extent',
    'postalarm wireless destination','postalarm wireless identity',
    'postalarm wireless mode','postalarm wireless metadata',
    'postalarm wireless tree','postalarm wireless owner',
    'postalarm wireless coverage','postalarm wireless edge',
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
        print('V1421_WINDOWS_SUCCESS_WIRELESS_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1421_WINDOWS_SUCCESS_WIRELESS_ROUTE installed=1 '
          'original_frontier_predecessor=1 original_setter_identity=1 '
          'execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
