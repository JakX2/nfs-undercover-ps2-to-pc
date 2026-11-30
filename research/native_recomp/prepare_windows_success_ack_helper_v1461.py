#!/usr/bin/env python3
"""Default-off original Windows V1461 post-third-ACK helper installer.

Compose exactly one already-authenticated V1460 original route and the
existing V1176 original guest-label verification and native helper witness.
No guessed instruction or substitute acknowledgement is inserted.
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_ack_v1460 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS, ACK_MODE,
    preflight as preflight_ack, install as install_ack,
)
from prepare_v1176_ack_helper import install as install_helper

HELPER_MODE='#define UNDERCOVER_V1175_PRIVATE_ACK_HELPER 1\n'


def preflight(root:Path,host:Path=HERE)->None:
    preflight_ack(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1175_PRIVATE_ACK_HELPER',
                   'V1175_ACK_HELPER_RETURN','ack_helper_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1461 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    # The nested V1460 preflight and its post-dispatch validator own
    # the V1152-created epilogue witness; it cannot exist yet here.
    for name in ('wii_second_completion_ack_v950.h',
                 'wii_bounded_ack_call_route_v956.h'):
        path=directory/name
        if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>1024*1024:
            raise ValueError('Windows V1461 helper predecessor')


def validate_ack(root:Path)->None:
    directory=root/'nWiiRuntime/include/undercover'
    path=directory/'v958_private_second_ack.h'
    if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>1024*1024:
        raise ValueError('Windows V1461 private identity')
    content=path.read_text(encoding='utf-8')
    if content.count(ACK_MODE)!=1 or HELPER_MODE in content:
        raise ValueError('Windows V1461 private identity')


def install(dol:bytes,elf:bytes,root:Path,host:Path=HERE)->None:
    if type(dol) is not bytes or type(elf) is not bytes or len(dol)>MAX_DOL or len(elf)>64*1024*1024:
        raise ValueError('Windows V1461 original input size')
    preflight(root,host)
    install_ack(dol,elf,root,host)
    validate_ack(root)
    install_helper(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1461 source contract','Windows V1461 helper predecessor',
    'Windows V1461 private identity','Windows V1461 original input size',
    *('ACK helper '+x for x in ('geometry','predecessor','MSR','return',
                                'edge','render','destination','identity',
                                'mode','metadata','tree','owner','coverage')),
})


def public_reason(exc:BaseException)->str:
    s=str(exc)
    return s.lower().replace(' ','_') if s in PUBLIC_REFUSALS else 'other'


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V1461_WINDOWS_ACK_HELPER_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1461_WINDOWS_ACK_HELPER_ROUTE installed=1 original_ack_predecessor=1 helper_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
