#!/usr/bin/env python3
"""Owner-only, source-authenticated successful Windows third SI route.

Compose the exact V995 shared-success predecessor and the existing V1029
native transfer/ABI liveness installer. Only then enable the independent,
default-off V1400 successful-response dispatch gate. No original data is
published or manually patched.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_frontier_v995 import (
    HERE, PUBLIC_REFUSALS as SUCCESS_REFUSALS,
    preflight as preflight_995, install as install_995
)
from prepare_v1029_third_transfer import install as install_third

PROOF='#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n'
MODE='#define UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_995(root,host)
    public=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    if ('UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD' not in public or
            'UNDERCOVER_V1400_SUCCESS_THIRD' not in public or
            'third_enabled()&&!error_frontier_enabled()&&!success_third_enabled()' not in public):
        raise ValueError('Windows V1400 source contract')


def enable_private(root: Path) -> None:
    path=root/'nWiiRuntime/include/undercover/v958_private_second_ack.h'
    if path.is_symlink() or not path.is_file():
        raise ValueError('Windows V1400 private identity')
    content=path.read_text(encoding='utf-8')
    required=('#define UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER 1\n',
              '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n',
              PROOF)
    if (any(content.count(x)!=1 for x in required) or
            MODE in content):
        raise ValueError('Windows V1400 private identity')
    out=content.replace(PROOF,PROOF+MODE,1)
    if out==content or out.count(MODE)!=1:
        raise ValueError('Windows V1400 private identity')
    path.write_text(out,encoding='utf-8')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1400 original input size')
    preflight(root,host)
    install_995(dol,elf,root,host)
    # This proves original instruction labels, call edges and incoming
    # r9/r10 liveness against the *same* authenticated original game.
    install_third(dol,elf,root,host)
    enable_private(root)


PUBLIC_REFUSALS=frozenset(SUCCESS_REFUSALS | {
    'Windows V1400 source contract','Windows V1400 private identity',
    'Windows V1400 original input size','third ABI proof','third geometry',
    'third tree','third owner','third coverage','third private seam',
})


def public_reason(exc: BaseException) -> str:
    v=str(exc)
    return (v.lower().replace(' ','_') if v in PUBLIC_REFUSALS else 'other')


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V1400_WINDOWS_SUCCESS_THIRD_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1400_WINDOWS_SUCCESS_THIRD_ROUTE installed=1 original_edges=6 '
          'abi_proof=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
