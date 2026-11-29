#!/usr/bin/env python3
"""Default-off V1450 native Windows original third SI dispatcher installer.

This composes the owner-authenticated V1440 RFI/vector predecessor with the
existing original V1161 private dispatcher label, edge and PI trace verifier.
It neither injects an interrupt nor translates or publishes proprietary code.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_rfi_v1440 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS,
    RFI_MODE, preflight as preflight_rfi, install as install_rfi,
)
from prepare_windows_success_handler_return_v1430 import (
    validate_modes, RETURN_MODE, HANDLER_MODE, HANDLER_RETURN_MODE,
)
from prepare_v1161_held_dispatch import install as install_dispatch

DISPATCH_MODE='#define UNDERCOVER_V1158_PRIVATE_HELD_DISPATCH 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_rfi(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1158_PRIVATE_HELD_DISPATCH',
                   'V1158_HELD_DISPATCH','held_dispatch_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1450 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    headers=('v667_private_si_dispatch_expectations.h',
             'wii_second_si_dispatch_v944.h',
             'wii_si_dispatch_v667.h',
             'wii_irq_return_witness_v482.h')
    if (directory.is_symlink() or not directory.is_dir() or any(
            (directory/name).is_symlink() or not (directory/name).is_file() or
            (directory/name).stat().st_size>1024*1024 for name in headers)):
        raise ValueError('Windows V1450 dispatcher predecessor')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1450 original input size')
    preflight(root,host)
    install_rfi(dol,elf,root,host)
    validate_modes(root,
                   additional=(RETURN_MODE,HANDLER_MODE,HANDLER_RETURN_MODE,RFI_MODE),
                   forbidden=(DISPATCH_MODE,))
    install_dispatch(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1450 source contract','Windows V1450 dispatcher predecessor',
    'Windows V1450 original input size',
    'held dispatcher geometry','held dispatcher tick','held dispatcher legacy',
    'held dispatcher shared guard','held dispatcher shared',
    'held dispatcher block','held dispatcher destination',
    'held dispatcher identity','held dispatcher trace','held dispatcher mode',
    'held dispatcher tree','held dispatcher coverage','held dispatcher owner',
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
        print('V1450_WINDOWS_THIRD_DISPATCH_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1450_WINDOWS_THIRD_DISPATCH_ROUTE installed=1 original_rfi_predecessor=1 original_dispatch_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
