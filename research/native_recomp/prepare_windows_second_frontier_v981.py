#!/usr/bin/env python3
"""Windows-specific original-free predecessor gate for the original V981 frontier.

The private V975 owner installer must be composed with frontier=True from
the V960 original ACK source, not applied a second time after V975 installation.
No new CPU state, guest instruction or synthetic SI request is introduced.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_windows_second_time_v975 import preflight as preflight_time, HERE
from prepare_v975_second_time import install as linux_install

def preflight(root:Path,host:Path)->None:
    preflight_time(root,host)
    dest=root/'nWiiRuntime/include/undercover'
    args=host/'wii_si_transfer_arguments_v981.h'
    generated=dest/'wii_si_transfer_arguments_v981.h'
    if (args.is_symlink() or not args.is_file() or
            args.stat().st_size>4*1024*1024 or
            generated.exists() or generated.is_symlink()):
        raise ValueError('Windows V981 transfer arguments')
    private=(dest/'v958_private_second_ack.h').read_text(encoding='utf-8')
    binding=(dest/'wii_live_irq_return_binding_v922.h').read_text(encoding='utf-8')
    if ('UNDERCOVER_V981_PRIVATE_FRONTIER' in private or
            'V981_TRANSFER_FRONTIER' in private or
            binding.count('SiBinding::handoff_second_ack(')!=1):
        raise ValueError('Windows V981 predecessor ownership')

def install(dol:bytes,elf:bytes,root:Path,host:Path)->None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V981 original input size')
    preflight(root,host)
    # The existing original-code installer authenticates native translated
    # instruction labels and all seven post-ACK time/helper edges; frontier
    # is the original fourth callsite, stopped before execution.
    linux_install(dol,elf,root,True,False,False)

PUBLIC_REFUSALS=frozenset((
    'Windows V981 transfer arguments','Windows V981 predecessor ownership',
    'Windows V981 original input size',
    'Windows V975 source root','Windows V975 runtime root',
    'Windows V975 predecessor missing','Windows V975 public header identity',
    'Windows V975 predecessor ownership',
    'time shared label','time shared tick','time shared guard',
    'time old hook','time tree','time owner','time destination',
    'transfer frontier geometry','source seam','second ACK label',
    'second ACK hook','second ACK tick','native IPC label identity',
    'native IPC label body','native IPC coverage','native IPC dispatch',
    'helper call label','helper direct native call','helper native return edge',
))

def public_reason(exc:BaseException)->str:
    val=str(exc)
    return (val.lower().replace(' ','_').replace('-','_').replace('/','_')
            if val in PUBLIC_REFUSALS else 'other')

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V981_WINDOWS_FRONTIER_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V981_WINDOWS_FRONTIER_ROUTE installed=1 original_call=4 call_executed=0 boot_verified=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
