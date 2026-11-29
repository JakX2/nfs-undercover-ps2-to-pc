#!/usr/bin/env python3
"""Stage the authentic V975 second-handler time helper on Windows.

Windows-specific, source-only predecessor preflight. The existing original
V975 installer privately verifies game DOL/ELF words and native call edges,
then extends the exact V958 owner image. This does not execute game code.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_v975_second_time import install as linux_install

HERE=Path(__file__).resolve().parent
REQUIRED_BINDING=(
    '#include "v939_private_second_vector.h"',
    '#include "wii_second_si_dispatch_v944.h"',
    '#include "wii_second_ack_live_v958.h"',
    'V951_DISPATCH_RESULT original_dispatcher=1',
    'SiBinding::handoff_second_ack(',
)
REQUIRED_SI=(
    '#include "wii_second_ack_live_v958.h"',
    'v958::ack.read(active_->controller_,off,value)',
    'v958::ack.write(active_->controller_,*off,value)',
    'handoff_second_ack(v958::ack',
)
REQUIRED_PRIVATE=(
    '#pragma once',
    '#include "wii_bounded_ack_call_route_v956.h"',
    'namespace undercover::wii::v958 {',
    'inline constexpr std::array<AckCallSpan,4> spans',
    'inline constexpr std::array<AckCallEdge,3> edges',
)

def preflight(root:Path,host:Path)->None:
    if (not isinstance(root,Path) or not isinstance(host,Path) or
            not root.is_dir() or root.is_symlink() or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('Windows V975 source root')
    dest=root/'nWiiRuntime/include/undercover'
    if not dest.is_dir() or dest.is_symlink():
        raise ValueError('Windows V975 runtime root')
    names=('wii_live_irq_return_binding_v922.h','wii_si_binding_v512.h',
           'wii_second_ack_live_v958.h','v958_private_second_ack.h',
           'wii_second_si_dispatch_v944.h','wii_second_completion_ack_v950.h',
           'wii_bounded_ack_call_route_v956.h','wii_handler_suffix_binding_v868.h')
    for name in names:
        p=dest/name
        if p.is_symlink() or not p.is_file():
            raise ValueError('Windows V975 predecessor missing')
    for name in ('wii_second_ack_live_v958.h',
                 'wii_second_si_dispatch_v944.h',
                 'wii_second_completion_ack_v950.h',
                 'wii_bounded_ack_call_route_v956.h'):
        if (dest/name).read_bytes()!=(host/name).read_bytes():
            raise ValueError('Windows V975 public header identity')
    binding=(dest/'wii_live_irq_return_binding_v922.h').read_text(encoding='utf-8')
    si=(dest/'wii_si_binding_v512.h').read_text(encoding='utf-8')
    private=(dest/'v958_private_second_ack.h').read_text(encoding='utf-8')
    handler=(dest/'wii_handler_suffix_binding_v868.h').read_text(encoding='utf-8')
    if (any(binding.count(v)!=1 for v in REQUIRED_BINDING) or
            any(si.count(v)!=1 for v in REQUIRED_SI) or
            any(private.count(v)!=1 for v in REQUIRED_PRIVATE) or
            handler.count('WINDOWS_RFI_CONTEXT_JOIN')!=1 or
            binding.count('if(v958::active())')!=2 or
            '#define UNDERCOVER_V975_PRIVATE_TIME' in private or
            'time_spans' in private or 'V975_TIME_ROUTE' in private):
        raise ValueError('Windows V975 predecessor ownership')

def install(dol:bytes,elf:bytes,root:Path,host:Path)->None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V975 original input size')
    preflight(root,host)
    # This original-code installer validates each native instruction label,
    # original direct branch and privately rendered V958 predecessor words.
    linux_install(dol,elf,root,False,False,False)

PUBLIC_REFUSALS=frozenset((
    'Windows V975 source root','Windows V975 runtime root',
    'Windows V975 predecessor missing','Windows V975 public header identity',
    'Windows V975 predecessor ownership','Windows V975 original input size',
    'time shared label','time shared tick','time shared guard',
    'time old hook','time tree','time owner','time destination',
    'source seam','second ACK label','second ACK hook','second ACK tick',
    'native IPC label identity','native IPC label body',
    'native IPC coverage','native IPC dispatch',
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
        print('V975_WINDOWS_SECOND_TIME_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V975_WINDOWS_SECOND_TIME_ROUTE installed=1 original_edges=7 execution=0 boot_verified=0')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
