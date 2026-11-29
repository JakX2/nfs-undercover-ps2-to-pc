#!/usr/bin/env python3
"""Default-off original Windows V1403 post-alarm native OS-time installer.

Reuse the authenticated V1402 callback and existing V1106 original label
verifier. The owner runner alone may supply proprietary input.
"""
from __future__ import annotations
import argparse,struct
from pathlib import Path
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_callback_v1402 import (
    HERE,PUBLIC_REFUSALS as PRIOR_REFUSALS,THIRD_MODE,ALARM_MODE,CALLBACK_MODE,
    preflight as preflight_callback,install as install_callback,
)
from prepare_v1106_postalarm_time import install as install_time

TIME_MODE='#define UNDERCOVER_V1103_PRIVATE_POSTALARM_TIME 1\n'
GATE='#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n'


def preflight(root:Path,host:Path=HERE)->None:
    preflight_callback(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1103_PRIVATE_POSTALARM_TIME',
                   'V1103_POSTALARM_TIME_RETURN','third_postalarm_time_enabled()'):
        if needle not in source:raise ValueError('Windows V1403 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    if directory.is_symlink() or not directory.is_dir() or any(
        p.is_symlink() or not p.is_file() or p.stat().st_size>1024*1024
        for p in (directory/'v813_private_callback_time.h',
                  directory/'wii_callback_time_v810.h')):
        raise ValueError('Windows V1403 time predecessor')


def validate_callback(root:Path)->None:
    directory=root/'nWiiRuntime/include/undercover'
    path=directory/'v958_private_second_ack.h'
    if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>1024*1024:
        raise ValueError('Windows V1403 private identity')
    content=path.read_text(encoding='utf-8')
    required=(THIRD_MODE,ALARM_MODE,CALLBACK_MODE,GATE,
              '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n')
    if any(content.count(flag)!=1 for flag in required) or TIME_MODE in content:
        raise ValueError('Windows V1403 private identity')


def install(dol:bytes,elf:bytes,root:Path,host:Path=HERE)->None:
    if type(dol) is not bytes or type(elf) is not bytes or len(dol)>MAX_DOL or len(elf)>64*1024*1024:
        raise ValueError('Windows V1403 original input size')
    preflight(root,host)
    install_callback(dol,elf,root,host)
    validate_callback(root)
    install_time(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS|{
    'Windows V1403 source contract','Windows V1403 time predecessor',
    'Windows V1403 private identity','Windows V1403 original input size',
    'postalarm time resume','postalarm time geometry','postalarm time destination',
    'postalarm time identity','postalarm time mode','postalarm time metadata',
    'postalarm time tree','postalarm time owner','postalarm time coverage',
})


def public_reason(exc:BaseException)->str:
    s=str(exc)
    return s.lower().replace(' ','_') if s in PUBLIC_REFUSALS else 'other'


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path);p.add_argument('elf',type=Path);p.add_argument('generated',type=Path)
    args=p.parse_args()
    try:install(args.dol.read_bytes(),args.elf.read_bytes(),args.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V1403_WINDOWS_SUCCESS_TIME_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1403_WINDOWS_SUCCESS_TIME_ROUTE installed=1 original_callback_predecessor=1 original_time_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':raise SystemExit(main())
