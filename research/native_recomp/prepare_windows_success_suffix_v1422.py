#!/usr/bin/env python3
"""Default-off V1422 original Windows post-wireless suffix private installer."""
from __future__ import annotations
import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_wireless_v1421 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    THIRD_ROUTE, GATE, THIRD_MODE, ALARM_MODE, CALLBACK_MODE,
    TIME_MODE, FRONTIER_MODE, WIRELESS_MODE,
    preflight as preflight_wireless, install as install_wireless,
)
from prepare_v1124_postalarm_suffix import install as install_suffix

SUFFIX_MODE='#define UNDERCOVER_V1123_PRIVATE_POSTALARM_SUFFIX 1\n'
WITNESS='wii_callback_suffix_v841.h'

def preflight(root: Path, host: Path=HERE) -> None:
    preflight_wireless(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1123_PRIVATE_POSTALARM_SUFFIX',
                   'V1123_POSTALARM_SUFFIX','third_postalarm_suffix_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1422 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    # V1047 is installed in the nested V1403 stage, after this preflight.
    # The post-V1421 validator below checks its exact identity instead.
    for name in ('v847_private_wireless_wrapper.h','wii_wireless_wrapper_v844.h',
                 'v831_private_callback_frontier.h'):
        target=directory/name
        if directory.is_symlink() or not directory.is_dir() or target.is_symlink() or (
                not target.is_file() or target.stat().st_size>1024*1024):
            raise ValueError('Windows V1422 suffix predecessor')
    witness=host/WITNESS
    if (witness.is_symlink() or not witness.is_file() or
            not 0<witness.stat().st_size<=1024*1024):
        raise ValueError('Windows V1422 source witness')

def validate_wireless(root: Path, host: Path=HERE) -> None:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    if (directory.is_symlink() or not directory.is_dir() or private.is_symlink() or
            not private.is_file() or private.stat().st_size>1024*1024):
        raise ValueError('Windows V1422 private identity')
    content=private.read_text(encoding='utf-8')
    required=(THIRD_ROUTE,GATE,THIRD_MODE,ALARM_MODE,CALLBACK_MODE,
              TIME_MODE,FRONTIER_MODE,WIRELESS_MODE)
    if any(content.count(flag)!=1 for flag in required) or SUFFIX_MODE in content:
        raise ValueError('Windows V1422 private identity')
    suffix=directory/'wii_third_alarm_suffix_v1047.h'
    witness=host/'wii_third_alarm_suffix_v1047.h'
    if (suffix.is_symlink() or not suffix.is_file() or
            suffix.stat().st_size>1024*1024 or witness.is_symlink() or
            not witness.is_file() or suffix.read_bytes()!=witness.read_bytes()):
        raise ValueError('Windows V1422 suffix predecessor')

def ensure_witness(root: Path, host: Path=HERE) -> None:
    directory=root/'nWiiRuntime/include/undercover'
    source=host/WITNESS
    target=directory/WITNESS
    if (directory.is_symlink() or not directory.is_dir() or source.is_symlink() or
            not source.is_file() or not 0<source.stat().st_size<=1024*1024 or
            target.is_symlink()):
        raise ValueError('Windows V1422 source witness')
    expected=source.read_bytes()
    if target.exists():
        if (not target.is_file() or target.stat().st_size!=len(expected) or
                target.read_bytes()!=expected):
            raise ValueError('Windows V1422 source witness')
    else:
        # Original-free witness, never an original Wii instruction fragment.
        target.write_bytes(expected)

def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1422 original input size')
    preflight(root,host)
    install_wireless(dol,elf,root,host)
    validate_wireless(root,host)
    ensure_witness(root,host)
    install_suffix(dol,elf,root,host)

PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1422 source contract','Windows V1422 suffix predecessor',
    'Windows V1422 source witness','Windows V1422 private identity',
    'Windows V1422 original input size',
    'postalarm suffix geometry','postalarm suffix destination',
    'postalarm suffix identity','postalarm suffix mode','postalarm suffix metadata',
    'postalarm suffix tree','postalarm suffix owner','postalarm suffix coverage',
    'postalarm suffix resume','indirect label','indirect LR','indirect dispatch',
    'indirect fallback',
})

def public_reason(exc: BaseException) -> str:
    value=str(exc)
    return value.lower().replace(' ','_') if value in PUBLIC_REFUSALS else 'other'

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V1422_WINDOWS_SUCCESS_SUFFIX_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1422_WINDOWS_SUCCESS_SUFFIX_ROUTE installed=1 original_wireless_predecessor=1 original_suffix_identity=1 execution=0 boot_verified=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
