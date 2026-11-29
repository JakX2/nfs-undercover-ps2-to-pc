#!/usr/bin/env python3
"""Stage original V958 second SI acknowledgement after the Windows V954 path.

Opt-in, fail-closed installer. The shared V958 owner installer authenticates
original DOL/ELF words, call edges and generated native labels. No private
original bytes are copied into public files or logs.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_v958_second_ack import install as linux_install

HERE=Path(__file__).resolve().parent
REQUIRED_BINDING=(
    '#include "wii_second_si_dispatch_v944.h"',
    'inline thread_local SecondSiDispatchWitness second_dispatch(v667::expected);',
    'if(!second_dispatch_enabled())std::_Exit(0);',
    'V951_DISPATCH_RESULT original_dispatcher=1 original_leaves=4',
)
REQUIRED_HANDLER=(
    '#include "wii_live_irq_return_binding_v922.h"',
    'WINDOWS_RFI_CONTEXT_JOIN',
    'v922::begin(c,pc,w);',
)
REQUIRED_SI=(
    '#include "wii_postack_transfer_device_v771.h"',
    'static bool active()noexcept{return active_!=nullptr;}',
)

def preflight(root:Path,host:Path)->None:
    if (not isinstance(root,Path) or not isinstance(host,Path) or
            not root.is_dir() or root.is_symlink() or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('Windows V960 source root')
    dest=root/'nWiiRuntime/include/undercover'
    if not dest.is_dir() or dest.is_symlink():
        raise ValueError('Windows V960 runtime root')
    names=('wii_second_si_dispatch_v944.h','v939_private_second_vector.h',
           'v667_private_si_dispatch_expectations.h',
           'wii_live_irq_return_binding_v922.h',
           'wii_handler_suffix_binding_v868.h',
           'wii_si_binding_v512.h','wii_postack_transfer_device_v771.h')
    for name in names:
        p=dest/name
        if p.is_symlink() or not p.is_file():
            raise ValueError('Windows V960 predecessor missing')
    if (dest/'wii_second_si_dispatch_v944.h').read_bytes() != (
            host/'wii_second_si_dispatch_v944.h').read_bytes():
        raise ValueError('Windows V960 dispatcher identity')
    binding=(dest/'wii_live_irq_return_binding_v922.h').read_text(encoding='utf-8')
    handler=(dest/'wii_handler_suffix_binding_v868.h').read_text(encoding='utf-8')
    si=(dest/'wii_si_binding_v512.h').read_text(encoding='utf-8')
    if (any(binding.count(x)!=1 for x in REQUIRED_BINDING) or
            any(handler.count(x)!=1 for x in REQUIRED_HANDLER) or
            any(si.count(x)!=1 for x in REQUIRED_SI) or
            # The authentic V777 transfer binding checks the MMIO state
            # separately for 32-bit reads and writes. Requiring exactly one
            # wrongly refuses the actual already-authenticated Windows image.
            si.count('si_transfer_device.stage()')!=2 or
            # V672 separately checks completion state in write, invalid
            # access and checked read paths. V958 reuses those three sites.
            si.count('si_completion_ack_trace.phase()')!=3):
        raise ValueError('Windows V960 predecessor ownership')
    generated=('wii_second_completion_ack_v950.h',
               'wii_bounded_ack_call_route_v956.h',
               'wii_second_ack_live_v958.h','v958_private_second_ack.h')
    if (any((dest/name).exists() or (dest/name).is_symlink() for name in generated) or
            'v958::active()' in binding or
            'v958::ack.read' in si or 'v958::ack.write' in si):
        raise ValueError('Windows V960 repeated ACK install')

def install(dol:bytes,elf:bytes,root:Path,host:Path)->None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V960 original input size')
    preflight(root,host)
    linux_install(dol,elf,root,host)

PUBLIC_REFUSALS=frozenset((
    'Windows V960 source root','Windows V960 runtime root',
    'Windows V960 predecessor missing','Windows V960 dispatcher identity',
    'Windows V960 predecessor ownership','Windows V960 repeated ACK install',
    'Windows V960 original input size',
    'second ACK label','second ACK hook','second ACK tick',
    'second ACK tree','second ACK owner','second ACK destination',
    'source seam','native IPC label identity','native IPC label body',
    'native IPC coverage','native IPC dispatch','helper call label',
    'helper direct native call','helper native return edge',
))

def public_reason(exc:BaseException)->str:
    # Never emit guest addresses, original instructions, memory, or paths.
    value=str(exc)
    return (value.lower().replace(' ','_').replace('-','_').replace('/','_')
            if value in PUBLIC_REFUSALS else 'other')

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V960_WINDOWS_ACK_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V960_WINDOWS_ACK_ROUTE installed=1 original_edges=3 exclusive_device=1 execution=0 boot_verified=0')
    return 0
if __name__=='__main__':
    raise SystemExit(main())
