#!/usr/bin/env python3
"""Default-off V1440 original Windows third RFI + vector join installer.

Compose V1430 original callback/handler return with the existing V1152
original-identity original scheduler/vector installer. No synthetic IRQ
injection, original instruction substitution or private code publishing.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_success_handler_return_v1430 import (
    HERE, PUBLIC_REFUSALS as PRIOR_REFUSALS, BASE, RETURN_MODE,
    HANDLER_MODE, HANDLER_RETURN_MODE,
    preflight as preflight_handler, install as install_handler,
    validate_modes,
)
from prepare_v1152_held_epilogue import install as install_epilogue

RFI_MODE='#define UNDERCOVER_V1151_PRIVATE_HELD_EPILOGUE 1\n'


def preflight(root: Path, host: Path=HERE) -> None:
    preflight_handler(root,host)
    source=(host/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
    for needle in ('UNDERCOVER_V1151_PRIVATE_HELD_EPILOGUE',
                   'V1151_HELD_PENDING_RFI','V1151_HELD_VECTOR_JOIN',
                   'held_epilogue_enabled()'):
        if needle not in source:
            raise ValueError('Windows V1440 source contract')
    directory=root/'nWiiRuntime/include/undercover'
    headers=('v922_private_irq_return.h','v939_private_second_vector.h',
             'v663_private_external_expectations.h',
             'wii_second_si_dispatch_v944.h',
             'wii_pending_external_reentry_v932.h')
    if (directory.is_symlink() or not directory.is_dir() or any(
            (directory/name).is_symlink() or not (directory/name).is_file() or
            (directory/name).stat().st_size>1024*1024 for name in headers)):
        raise ValueError('Windows V1440 RFI predecessor')


def install(dol: bytes, elf: bytes, root: Path, host: Path=HERE) -> None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V1440 original input size')
    preflight(root,host)
    install_handler(dol,elf,root,host)
    validate_modes(root,additional=(RETURN_MODE,HANDLER_MODE,HANDLER_RETURN_MODE),
                   forbidden=(RFI_MODE,))
    install_epilogue(dol,elf,root,host)


PUBLIC_REFUSALS=frozenset(PRIOR_REFUSALS | {
    'Windows V1440 source contract','Windows V1440 RFI predecessor',
    'Windows V1440 original input size',
    'held epilogue tick','held epilogue legacy','held epilogue shared',
    'held epilogue block','held epilogue geometry','held epilogue vector',
    'held epilogue destination','held epilogue identity','held epilogue mode',
    'held epilogue tree','held epilogue coverage','held epilogue owner',
    'held epilogue resume',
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
        print('V1440_WINDOWS_THIRD_RFI_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V1440_WINDOWS_THIRD_RFI_ROUTE installed=1 original_handler_predecessor=1 original_rfi_identity=1 execution=0 boot_verified=0')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
