#!/usr/bin/env python3
"""Fail-closed, opt-in instrumentation of the SHA-pinned public NWiiRecomp emitter.

Run only on an ephemeral upstream checkout, before translation. No guest
executables, addresses, symbols or translated source are stored here.
"""
from __future__ import annotations

import argparse
from pathlib import Path

HERE=Path(__file__).resolve().parent
RECOMP=Path('nWiiRecomp/src/recompiler.cpp')
HEADER=Path('nWiiRuntime/include/runtime/call_trace.h')
ACTIVE='NWII_TRACE_SCOPE(0x'
UNKNOWN='NWII_TRACE_UNKNOWN(target, ctx)'
FATAL='NWII_TRACE_FATAL_UNKNOWN(target, 1)'
CHANGES=(
    # Header emitter is shared by split and unsplit generated output.
    (r'    out << "#include <cstdlib>\n\n";',
     r'    out << "#include <cstdlib>\n";' + '\n' +
     r'    out << "#include \"runtime/call_trace.h\"\n\n";', 1),
    # Emitted original PPC function, including low-memory interpreter routes.
    (r'  out << "void " << func_name << "(CPUContext& ctx) {\n";',
     r'  out << "void " << func_name << "(CPUContext& ctx) {\n";' + '\n' +
     r'  out << "    NWII_TRACE_SCOPE(0x" << std::hex << std::uppercase' + '\n' +
     r'      << func.start_address << std::dec << ", ctx, 0);\n";', 1),
    # Split-mode HLE name wrappers.
    (r'          out << "void " << func_name << "(nwii::runtime::CPUContext& ctx) {\n";',
     r'          out << "void " << func_name << "(nwii::runtime::CPUContext& ctx) {\n";' + '\n' +
     r'          out << "    NWII_TRACE_SCOPE(0x" << std::hex << std::uppercase' + '\n' +
     r'              << start_addr << std::dec << ", ctx, 1);\n";', 1),
    # Direct HLE dispatch is used in both split and unsplit generators.
    (r'              << start_addr << std::dec << ": " << hle_target' + '\n' +
     r'              << "(ctx); ctx.pc = ctx.lr; break;\n";',
     r'              << start_addr << std::dec << ": { NWII_TRACE_SCOPE(0x" << std::hex' + '\n' +
     r'              << std::uppercase << start_addr << std::dec << ", ctx, 1); " << hle_target' + '\n' +
     r'              << "(ctx); ctx.pc = ctx.lr; } break;\n";', 2),
    # Fatal unknown-dispatch termination: retain std::exit semantics.
    (r'    out << "                if (!found) std::exit(1);\n";',
     r'    out << "                if (!found) NWII_TRACE_FATAL_UNKNOWN(target, 1);\n";', 1),
    # Unknown-dispatch cases in both split and unsplit generators.
    (r'    out << "            default: {\n";',
     r'    out << "            default: {\n";' + '\n' +
     r'    out << "                NWII_TRACE_UNKNOWN(target, ctx);\n";', 2),
)


def install(root:Path, host:Path=HERE)->str:
    if root.is_symlink() or not root.is_dir():
        raise ValueError('source_root')
    target=root/RECOMP
    header=root/HEADER
    template=host/'call_trace.h'
    if any(p.is_symlink() for p in (target,header,template)) or not target.is_file() or not template.is_file():
        raise ValueError('source_layout')
    source=target.read_text(encoding='utf-8')
    content=template.read_text(encoding='utf-8')
    if not 10000<len(source)<2_000_000 or not 1000<len(content)<128_000:
        raise ValueError('source_size')
    # A previous invocation must be byte-for-byte identical; never silently
    # accept an unrelated partial instrumentation or edited trace header.
    if ACTIVE in source:
        if source.count(ACTIVE)!=4 or source.count(UNKNOWN)!=2 or source.count(FATAL)!=1 or not header.is_file() or header.read_text(encoding='utf-8')!=content:
            raise ValueError('source_modified')
        return 'already'
    if header.exists() or header.is_symlink() or 'NWII_TRACE_' in source:
        raise ValueError('source_modified')
    for old,new,count in CHANGES:
        if source.count(old)!=count or new in source:
            raise ValueError('source_seam')
    for old,new,count in CHANGES:
        source=source.replace(old,new,count)
    if source.count(ACTIVE)!=4 or source.count(UNKNOWN)!=2 or source.count(FATAL)!=1:
        raise ValueError('source_result')
    if not header.parent.is_dir() or header.parent.is_symlink():
        raise ValueError('source_layout')
    # No output contains original data. The caller operates under a private
    # scratch checkout and performs a complete cleanup after the run.
    header.write_text(content,encoding='utf-8')
    target.write_text(source,encoding='utf-8')
    return 'installed'


def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('upstream',type=Path)
    args=ap.parse_args()
    try:state=install(args.upstream)
    except (OSError,ValueError,UnicodeError):
        print('NATIVE_TRACE_EMITTER installed=0 reason=source_contract')
        return 1
    print('NATIVE_TRACE_EMITTER installed=1 result='+state)
    return 0


if __name__=='__main__':
    raise SystemExit(main())
