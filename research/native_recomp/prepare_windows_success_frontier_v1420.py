#!/usr/bin/env python3
"""Stage a default-off Windows V1420 original wireless setter callsite.

This composes the prior privately authenticated V1403 OS-time installer and
the existing V1113 original PPC label/edge frontier installer. It cannot
execute the game or claim a native Windows game boot.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_time_v1403 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    THIRD_MODE, ALARM_MODE, CALLBACK_MODE, TIME_MODE, GATE,
    preflight as preflight_time, install as install_time,
)
from prepare_v1113_postalarm_frontier import install as install_frontier

FRONTIER_MODE='#define UNDERCOVER_V1111_PRIVATE_POSTALARM_FRONTIER 1\n'
THIRD_ROUTE='#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_time(root,host)
    public=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for key in ('UNDERCOVER_V1111_PRIVATE_POSTALARM_FRONTIER',
                'V1111_POSTALARM_FRONTIER',
                'third_postalarm_frontier_enabled()'):
        if key not in public:
            raise ValueError('Windows V1420 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    # V831 is staged by the existing Windows transfer predecessors.
    # The V1047 suffix witness is installed by install_time() below.
    # Requiring it here rejects the valid V1403 -> V1420 order.
    headers=('v831_private_callback_frontier.h',
             'wii_callback_frontier_v829.h')
    if directory.is_symlink() or not directory.is_dir() or any(
            (directory/name).is_symlink() or
            not (directory/name).is_file() or
            (directory/name).stat().st_size>1024*1024
            for name in headers):
        raise ValueError('Windows V1420 frontier predecessor')


def validate_time(root: Path, host: Path=HERE) -> None:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    if (directory.is_symlink() or not directory.is_dir() or
            private.is_symlink() or not private.is_file() or
            private.stat().st_size>1024*1024):
        raise ValueError('Windows V1420 private identity')
    flags=private.read_text(encoding='utf-8')
    required=(THIRD_MODE,ALARM_MODE,CALLBACK_MODE,TIME_MODE,GATE,THIRD_ROUTE)
    if any(flags.count(key)!=1 for key in required) or FRONTIER_MODE in flags:
        raise ValueError('Windows V1420 private identity')
    # Only after V1403 has run is its exact V1047 suffix witness required.
    # The underlying V1106 installer also checks this original-free
    # public header identity during the preceding guest-code validation.
    witness=directory/'wii_third_alarm_suffix_v1047.h'
    reference=host/'wii_third_alarm_suffix_v1047.h'
    if (witness.is_symlink() or not witness.is_file() or
            witness.stat().st_size>1024*1024 or reference.is_symlink() or
            not reference.is_file() or
            witness.read_text(encoding='utf-8')!=reference.read_text(encoding='utf-8')):
        raise ValueError('Windows V1420 frontier predecessor')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1420 original input size')
    preflight(root,host)
    install_time(dol,elf,root,host)
    validate_time(root,host)
    install_frontier(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1420 source contract','Windows V1420 frontier predecessor',
    'Windows V1420 private identity','Windows V1420 original input size',
    'postalarm frontier geometry','postalarm frontier destination',
    'postalarm frontier identity','postalarm frontier mode',
    'postalarm frontier metadata','postalarm frontier tree',
    'postalarm frontier owner','postalarm frontier coverage',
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
        print('V1420_WINDOWS_SUCCESS_FRONTIER_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1420_WINDOWS_SUCCESS_FRONTIER_ROUTE installed=1 '
          'original_time_predecessor=1 original_frontier_identity=1 '
          'call_executed=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
