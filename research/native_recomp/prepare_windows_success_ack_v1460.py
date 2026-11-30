#!/usr/bin/env python3
"""Default-off original Windows V1460 native third SI completion ACK staging.

Compose exactly one V1450 original dispatcher and the existing V1169
private original-label/bus authentication. No guest code or hardware mock
is injected; the original Windows run must opt in separately.
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_dispatch_v1450 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS, DISPATCH_MODE,
    preflight as preflight_dispatch, install as install_dispatch,
)
from prepare_v1169_third_ack import install as install_ack

ACK_MODE='#define UNDERCOVER_V1167_PRIVATE_THIRD_ACK 1\n'
EPILOGUE_WITNESS='wii_held_pending_epilogue_v1149.h'


def preflight(root: Path,host: Path=HERE)->None:
    preflight_dispatch(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1167_PRIVATE_THIRD_ACK',
                   'V1167_THIRD_ACK','third_ack_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1460 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    for name in ('wii_second_completion_ack_v950.h',
                 'wii_bounded_ack_call_route_v956.h'):
        path=directory/name
        if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>1024*1024:
            raise ValueError('Windows V1460 ACK predecessor')


    # V1152 creates this file during install_dispatch(), and refuses
    # an already-existing destination. Validate the public source now;
    # authenticate the installed copy only after that predecessor runs.
    witness=host/EPILOGUE_WITNESS
    staged=directory/EPILOGUE_WITNESS
    if (witness.is_symlink() or not witness.is_file() or
            not 0<witness.stat().st_size<=1024*1024 or
            staged.exists() or staged.is_symlink()):
        raise ValueError('Windows V1460 ACK predecessor')


def validate_epilogue_witness(root:Path,host:Path=HERE)->None:
    directory=root/'nWiiRuntime/include/undercover'
    witness=host/EPILOGUE_WITNESS
    staged=directory/EPILOGUE_WITNESS
    if (directory.is_symlink() or not directory.is_dir() or
            witness.is_symlink() or not witness.is_file() or
            not 0<witness.stat().st_size<=1024*1024 or
            staged.is_symlink() or not staged.is_file() or
            staged.stat().st_size!=witness.stat().st_size or
            staged.read_bytes()!=witness.read_bytes()):
        raise ValueError('Windows V1460 ACK predecessor')


def validate_dispatch(root: Path)->None:
    directory=root/'nWiiRuntime/include/undercover'
    path=directory/'v958_private_second_ack.h'
    if directory.is_symlink() or path.is_symlink() or not path.is_file() or path.stat().st_size>1024*1024:
        raise ValueError('Windows V1460 private identity')
    content=path.read_text(encoding='utf-8')
    if content.count(DISPATCH_MODE)!=1 or ACK_MODE in content:
        raise ValueError('Windows V1460 private identity')


def install(dol:bytes,elf:bytes,root:Path,host:Path=HERE)->None:
    if type(dol) is not bytes or type(elf) is not bytes or len(dol)>MAX_DOL or len(elf)>64*1024*1024:
        raise ValueError('Windows V1460 original input size')
    preflight(root,host)
    install_dispatch(dol,elf,root,host)
    validate_dispatch(root)
    validate_epilogue_witness(root,host)
    install_ack(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1460 source contract','Windows V1460 ACK predecessor',
    'Windows V1460 private identity','Windows V1460 original input size',
    *('third ACK '+x for x in ('tick','hook','geometry','bus','destination',
                              'identity','mode','metadata','tree','owner','coverage')),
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
        print('V1460_WINDOWS_THIRD_ACK_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1460_WINDOWS_THIRD_ACK_ROUTE installed=1 original_dispatch_predecessor=1 original_ack_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
