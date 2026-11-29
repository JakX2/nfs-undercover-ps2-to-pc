#!/usr/bin/env python3
"""Default-off V1430 original Windows post-wireless handler return installer."""
from __future__ import annotations
import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_suffix_v1422 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    THIRD_ROUTE,GATE,THIRD_MODE,ALARM_MODE,CALLBACK_MODE,TIME_MODE,
    FRONTIER_MODE,WIRELESS_MODE,SUFFIX_MODE,
    preflight as preflight_suffix, install as install_suffix,
)
from prepare_v1134_postalarm_return import install as install_return
from prepare_v1141_postalarm_handler import install as install_handler
from prepare_v1146_postalarm_handler_return import install as install_handler_return

RETURN_MODE='#define UNDERCOVER_V1132_PRIVATE_POSTALARM_RETURN 1\n'
HANDLER_MODE='#define UNDERCOVER_V1139_PRIVATE_POSTALARM_HANDLER 1\n'
HANDLER_RETURN_MODE='#define UNDERCOVER_V1145_PRIVATE_POSTALARM_HANDLER_RETURN 1\n'
BASE=(THIRD_ROUTE,GATE,THIRD_MODE,ALARM_MODE,CALLBACK_MODE,TIME_MODE,
      FRONTIER_MODE,WIRELESS_MODE,SUFFIX_MODE)


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_suffix(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1132_PRIVATE_POSTALARM_RETURN',
                   'UNDERCOVER_V1139_PRIVATE_POSTALARM_HANDLER',
                   'UNDERCOVER_V1145_PRIVATE_POSTALARM_HANDLER_RETURN',
                   'V1132_POSTALARM_RETURN','V1139_POSTALARM_HANDLER',
                   'V1145_POSTALARM_HANDLER_RETURN'):
        if needle not in source:
            raise ValueError('Windows V1430 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    headers=('v850_private_callback_return.h','v868_private_handler_suffix.h',
             'v919_private_handler_epilogue.h','v920_private_handler_resume.h',
             'wii_callback_return_v846.h','wii_handler_suffix_guard_v868.h',
             'wii_handler_index_branch_v911.h')
    if (directory.is_symlink() or not directory.is_dir() or any(
            (directory/n).is_symlink() or not (directory/n).is_file() or
            (directory/n).stat().st_size>1024*1024 for n in headers)):
        raise ValueError('Windows V1430 handler predecessor')


def validate_modes(root: Path, additional=(), forbidden=()) -> None:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    if (directory.is_symlink() or not directory.is_dir() or private.is_symlink() or
            not private.is_file() or private.stat().st_size>1024*1024):
        raise ValueError('Windows V1430 private identity')
    content=private.read_text(encoding='utf-8')
    if (any(content.count(flag)!=1 for flag in BASE+tuple(additional)) or
            any(flag in content for flag in forbidden)):
        raise ValueError('Windows V1430 private identity')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1430 original input size')
    preflight(root,host)
    install_suffix(dol,elf,root,host)
    validate_modes(root,forbidden=(RETURN_MODE,HANDLER_MODE,HANDLER_RETURN_MODE))
    install_return(dol,elf,root,host)
    validate_modes(root,additional=(RETURN_MODE,),forbidden=(HANDLER_MODE,HANDLER_RETURN_MODE))
    install_handler(dol,elf,root,host)
    validate_modes(root,additional=(RETURN_MODE,HANDLER_MODE,),forbidden=(HANDLER_RETURN_MODE,))
    install_handler_return(dol,elf,root,host)

PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1430 source contract','Windows V1430 handler predecessor',
    'Windows V1430 private identity','Windows V1430 original input size',
    'postalarm return geometry','postalarm return caller','postalarm return destination',
    'postalarm return identity','postalarm return metadata','postalarm return tree',
    'postalarm return owner','postalarm return coverage','postalarm return label',
    'postalarm return legacy','postalarm return dispatch hook',
    'held handler geometry','held handler census','held handler destination',
    'held handler identity','held handler mode','held handler tree',
    'held handler owner','held handler coverage','held handler label',
    'held handler legacy','held handler resume',
    'held return geometry','held return legacy','held return block',
    'held return dispatcher','held return destination','held return identity',
    'held return mode','held return tree','held return owner','held return coverage',
} )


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
        print('V1430_WINDOWS_HANDLER_RETURN_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1430_WINDOWS_HANDLER_RETURN_ROUTE installed=1 original_suffix_predecessor=1 original_handler_identity=1 execution=0 boot_verified=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
