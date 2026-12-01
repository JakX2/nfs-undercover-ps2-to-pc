#!/usr/bin/env python3
"""Default-off original Windows V1462 post-third-ACK callback frontier.

V1176 is intentionally installed ONCE with callback=True. Re-running the
V1461 helper installer would overwrite or refuse its private metadata.
Every original guest label, target, saved context and native hook remains
validated by the already-existing V1176 installer.
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_ack_helper_v1461 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS, ACK_MODE, HELPER_MODE,
    preflight as preflight_helper, install_ack, validate_ack,
)
from prepare_v1176_ack_helper import install as install_helper

CALLBACK_MODE='#define UNDERCOVER_V1180_PRIVATE_ACK_CALLBACK 1\n'


def preflight(root:Path,host:Path=HERE)->None:
    preflight_helper(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1180_PRIVATE_ACK_CALLBACK',
                   'V1180_ACK_CALLBACK_FRONTIER','ack_callback_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1462 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    for name in ('wii_callback_identity_v796.h',):
        path=directory/name
        if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>1024*1024:
            raise ValueError('Windows V1462 callback predecessor')


def validate_result(root:Path)->None:
    directory=root/'nWiiRuntime/include/undercover'
    private=directory/'v958_private_second_ack.h'
    helper=directory/'v1175_private_ack_helper.h'
    if (directory.is_symlink() or private.is_symlink() or helper.is_symlink()
            or not private.is_file() or not helper.is_file()
            or private.stat().st_size>1024*1024 or helper.stat().st_size>1024*1024):
        raise ValueError('Windows V1462 callback activation')
    meta=private.read_text(encoding='utf-8')
    native=helper.read_text(encoding='utf-8')
    if (any(meta.count(flag)!=1 for flag in (ACK_MODE,HELPER_MODE,CALLBACK_MODE))
            or 'HeldAckCallbackExpectation callback_expected{' not in native
            or 'callback_words=v958::success_callback_words;' not in native
            or 'callback_sites=v958::success_callback_sites;' not in native):
        raise ValueError('Windows V1462 callback activation')


def install(dol:bytes,elf:bytes,root:Path,host:Path=HERE)->None:
    if type(dol) is not bytes or type(elf) is not bytes or len(dol)>MAX_DOL or len(elf)>64*1024*1024:
        raise ValueError('Windows V1462 original input size')
    preflight(root,host)
    # Single-pass install of the original ACK predecessor and extended helper.
    install_ack(dol,elf,root,host)
    validate_ack(root)
    install_helper(dol,elf,root,host,callback=True)
    validate_result(root)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1462 source contract','Windows V1462 callback predecessor',
    'Windows V1462 callback activation','Windows V1462 original input size',
    *('ACK callback '+x for x in ('geometry','metadata','guard')),
    'ACK nested census','path census',
    'private installer comparison mismatch','private installer comparison tree',
    'private installer comparison baseline','private installer comparison route',
})


def public_reason(exc:BaseException)->str:
    s=str(exc)
    return s.lower().replace(' ','_') if s in PUBLIC_REFUSALS else 'other'


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    p.add_argument('--compare-owner-index',action='store_true')
    a=p.parse_args()
    try:
        dol,elf=a.dol.read_bytes(),a.elf.read_bytes()
        if a.compare_owner_index:
            from private_installer_equivalence import compare
            compare(dol,elf,a.generated,HERE,install)
        else:
            install(dol,elf,a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V1462_WINDOWS_ACK_CALLBACK_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1462_WINDOWS_ACK_CALLBACK_ROUTE installed=1 original_helper_predecessor=1 callback_target_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
