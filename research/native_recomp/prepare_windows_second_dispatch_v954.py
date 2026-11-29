#!/usr/bin/env python3
"""Opt-in Windows V954 dispatcher staging after authenticated V949 RFI/vector."""
from __future__ import annotations
import argparse
from pathlib import Path
import struct
from prepare_v419_full_start import MAX_DOL
from prepare_v951_second_dispatch import install as linux_install

HERE=Path(__file__).resolve().parent
REQUIRED_BINDING=(
    '#include "v939_private_second_vector.h"',
    'inline thread_local SecondVectorWitness second(second_expected);',
    'if(!second_enabled())std::_Exit(0);',
)
REQUIRED_HANDLER=(
    '#include "wii_live_irq_return_binding_v922.h"',
    'WINDOWS_RFI_CONTEXT_JOIN',
    'if(windows_rfi_enabled()){',
    'v922::begin(c,pc,w);',
)

def preflight(root:Path,host:Path)->None:
    if (not isinstance(root,Path) or not isinstance(host,Path) or
            not root.is_dir() or root.is_symlink() or
            not host.is_dir() or host.is_symlink()):
        raise ValueError('Windows V954 source root')
    dest=root/'nWiiRuntime/include/undercover'
    if not dest.is_dir() or dest.is_symlink():
        raise ValueError('Windows V954 runtime root')
    required=('wii_second_vector_v939.h','v939_private_second_vector.h',
              'v667_private_si_dispatch_expectations.h',
              'wii_live_irq_return_binding_v922.h',
              'wii_handler_suffix_binding_v868.h',
              'wii_irq_return_witness_v482.h')
    for name in required:
        p=dest/name
        if p.is_symlink() or not p.is_file():
            raise ValueError('Windows V954 V949 binding')
    if (dest/'wii_second_vector_v939.h').read_bytes() != (
            host/'wii_second_vector_v939.h').read_bytes():
        raise ValueError('Windows V954 second-vector identity')
    binding=(dest/'wii_live_irq_return_binding_v922.h').read_text(encoding='utf-8')
    handler=(dest/'wii_handler_suffix_binding_v868.h').read_text(encoding='utf-8')
    trace=(dest/'wii_irq_return_witness_v482.h').read_text(encoding='utf-8')
    if (any(binding.count(x)!=1 for x in REQUIRED_BINDING) or
            any(handler.count(x)!=1 for x in REQUIRED_HANDLER) or
            trace.count('si_dispatch_pi_reads.record(write,address,width,value,native);')!=1 or
            trace.count('#include "wii_si_dispatch_v667.h"')!=1):
        raise ValueError('Windows V954 RFI/vector ownership')
    if ((dest/'wii_second_si_dispatch_v944.h').exists() or
            (dest/'wii_second_si_dispatch_v944.h').is_symlink() or
            'second_dispatch_mmio' in trace or
            'second_dispatch_active_now()' in binding):
        raise ValueError('Windows V954 repeated install')

def install(dol:bytes,elf:bytes,root:Path,host:Path)->None:
    if (type(dol) is not bytes or type(elf) is not bytes or
            len(dol)>MAX_DOL or len(elf)>64*1024*1024):
        raise ValueError('Windows V954 original input size')
    preflight(root,host)
    # Reuse Linux V951's original instruction, 4 call-edge and
    # indirect-target authentication. This function does not execute code.
    linux_install(dol,elf,root,host)

PUBLIC_REFUSALS=frozenset((
    'Windows V954 source root','Windows V954 runtime root',
    'Windows V954 V949 binding','Windows V954 second-vector identity',
    'Windows V954 RFI/vector ownership','Windows V954 repeated install',
    'Windows V954 original input size',
    'second dispatcher label','second dispatcher tick',
    'second dispatcher scheduler','second dispatcher pre-tick',
    'second dispatcher shared','second dispatcher time',
    'second dispatcher tree','second dispatcher coverage',
    'second dispatcher entry','second dispatcher owner',
    'second dispatcher destination','source seam',
    'native IPC label identity','native IPC label body',
    'native IPC coverage','native IPC dispatch',
    'helper call label','helper direct native call',
    'helper native return edge',
))

def public_reason(exc:BaseException)->str:
    # Only public, preapproved category names. Never print game addresses,
    # original instruction words, private paths or raw exception messages.
    reason=str(exc)
    return (reason.lower().replace(' ','_').replace('-','_').replace('/','_')
            if reason in PUBLIC_REFUSALS else 'other')

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol',type=Path)
    p.add_argument('elf',type=Path)
    p.add_argument('generated',type=Path)
    a=p.parse_args()
    try:
        install(a.dol.read_bytes(),a.elf.read_bytes(),a.generated,HERE)
    except (OSError,ValueError,UnicodeError,IndexError,KeyError,struct.error) as exc:
        print('V954_WINDOWS_DISPATCH_ROUTE installed=0 reason='+public_reason(exc))
        return 1
    print('V954_WINDOWS_DISPATCH_ROUTE installed=1 original_edges=4 indirect=1 execution=0 boot_verified=0')
    return 0
if __name__=='__main__':
    raise SystemExit(main())
