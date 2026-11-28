#!/usr/bin/env python3
"""Stage the authentic V939 second-vector continuation after Windows V926.

This is an opt-in installer, not an execution or boot claim. It refuses to
modify a tree that lacks the exact native RFI binding, Windows saved-context
handoff, or original authenticated DOL/ELF geometry.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct

from prepare_v419_full_start import MAX_DOL
from prepare_v767_live_epilogue import geometry
from prepare_v939_second_vector import install as linux_install

HERE=Path(__file__).resolve().parent
HEADERS=(
    'wii_live_irq_return_binding_v922.h',
    'wii_pending_external_reentry_v932.h',
)
HANDLER_REQUIRED=(
    '#include "wii_live_irq_return_binding_v922.h"',
    'inline bool windows_rfi_enabled(){',
    'if(windows_rfi_enabled()){',
    'v922::begin(c,pc,w);',
    'WINDOWS_RFI_CONTEXT_JOIN',
)

def preflight(root:Path,host:Path)->None:
    if (not isinstance(root,Path) or not isinstance(host,Path) or
            not root.is_dir() or root.is_symlink() or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('Windows V949 native source root')
    dest=root/'nWiiRuntime/include/undercover'
    handler=dest/'wii_handler_suffix_binding_v868.h'
    if (dest.is_symlink() or not dest.is_dir() or
            handler.is_symlink() or not handler.is_file()):
        raise ValueError('Windows V949 native RFI handler')
    for name in HEADERS:
        image=dest/name
        reference=host/name
        if (image.is_symlink() or not image.is_file() or
                reference.is_symlink() or not reference.is_file() or
                image.read_bytes()!=reference.read_bytes()):
            raise ValueError('Windows V949 original RFI binding identity')
    content=handler.read_text(encoding='utf-8')
    if any(content.count(marker)!=1 for marker in HANDLER_REQUIRED):
        raise ValueError('Windows V949 saved-context RFI ownership')
    for name in ('wii_second_vector_v939.h',
                 'v939_private_second_vector.h'):
        path=dest/name
        if path.exists() or path.is_symlink():
            raise ValueError('Windows V949 repeated second-vector install')

def install(dol:bytes,elf:bytes,root:Path,host:Path)->int:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V949 original input size')
    preflight(root,host)
    # The same original Wii DOL/ELF function and instruction geometry
    # already authenticated by the Windows V926 RFI installer.
    geometry(dol,elf)
    # V939 privately proves all 38 original vector labels, 20 trampoline
    # labels, dispatcher entry and native original-call coverage before edits.
    linux_install(dol,elf,root,host)
    return 59

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    args=p.parse_args()
    try:
        labels=install(args.dol.read_bytes(),args.elf.read_bytes(),
                       args.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error):
        print('V949_WINDOWS_SECOND_VECTOR_ROUTE installed=0')
        return 1
    print(f'V949_WINDOWS_SECOND_VECTOR_ROUTE installed=1 authenticated_labels={labels}'
          ' original_vector=1 original_trampoline=1 native_executed=0 boot_verified=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
