#!/usr/bin/env python3
"""AOT compile narrowly validated relocated AEMS callback snapshots.

Input/output stay owner-private. Capture banks after original relocation;
never load captured guest memory into a fresh game. At runtime the original
loader must produce the exact callback bytes again. Unknown code is refused.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import struct
import sys

CORE_SHA = '35610fe4efaba7df3f3d7463cb13b900be0765d52da1ced258e4c1414fd8874f'
MEM2_BEGIN, MEM2_END = 0x90000000, 0x94000000
MAX_BANK = 16 * 1024 * 1024
# Only the instruction families observed in verified straight-line callbacks.
# Direct branches, tail calls, computed returns, traps and unknown opcodes
# are deliberately not handled by this initial bank adapter.
ALLOWED = {'stwu', 'stw', 'addi', 'addis', 'or', 'mtspr', 'ori', 'bcctr',
           'lwz', 'mfspr', 'bclr', 'stmw'}


@dataclass(frozen=True)
class Callback:
    record: int
    offset: int
    code: bytes


@dataclass(frozen=True)
class Bank:
    size: int
    version: int
    code_end: int
    count: int
    callbacks: tuple[Callback, ...]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse_bank(data, base, decode):
    """The observed RX9E69 ABKC class layout; refuse other layouts."""
    def u32(off):
        require(0 <= off <= len(data) - 4, 'bank word outside input')
        return struct.unpack_from('>I', data, off)[0]

    require(0x5c <= len(data) <= MAX_BANK and base % 4 == 0 and
            MEM2_BEGIN <= base <= MEM2_END - len(data), 'bank extent')
    require(data[:4] == b'ABKC' and u32(4) == 0x01010202, 'bank format')
    require(u32(0x14) == len(data), 'bank size mismatch')
    end, record = u32(0x18), u32(0x1c)
    count = struct.unpack_from('>H', data, 10)[0]
    require(record == 0x5c and 1 <= count <= 1024 and
            record < end <= len(data) and end % 4 == 0, 'bank layout')
    records = []
    for _ in range(count):
        require(record + 0x3c <= end, 'class record outside code extent')
        off = u32(record + 0x28) - base
        records.append((record, off))
        record += 0x3c + 4 * (data[record + 0x24] + data[record + 0x27])
    require(record <= end and len({off for _, off in records}) == count,
            'class extent or duplicate callback')
    callbacks = []
    for rec, off in sorted(records, key=lambda x: x[1]):
        require(record <= off < end and off % 4 == 0, 'callback offset')
        require(not callbacks or callbacks[-1].offset + len(callbacks[-1].code) <= off,
                'overlapping callbacks')
        pos = off
        while pos < end and pos - off < 65536:
            ins = decode(u32(pos))
            require(ins.op in ALLOWED, 'unsupported callback opcode')
            if ins.op in ('mfspr', 'mtspr'):
                require(ins.f['spr'] in (8, 9), 'unexpected special register')
            if ins.op == 'bcctr':
                require(ins.f['LK'] == 1 and ins.f['BO'] == 20 and ins.f['BI'] == 0,
                        'unsupported indirect call')
            pos += 4
            if ins.op == 'bclr':
                require(ins.f['LK'] == 0 and ins.f['BO'] == 20 and ins.f['BI'] == 0,
                        'unsupported return')
                break
        else:
            raise ValueError('missing bounded return')
        callbacks.append(Callback(rec, off, data[off:pos]))
    return Bank(len(data), u32(4), end, count, tuple(callbacks))


def generate(banks, decode, emitter):
    """Generate ordinary native C++ with actual guest LR on callback calls."""
    lines = ['// Owner-private generated AEMS code; do not commit or distribute.',
             '#include "rt.h"', '#include <cstring>', '#include <cstdio>', '#include <cstdlib>', 'namespace {']
    dispatch = []
    bodies = {}
    for i, bank in enumerate(banks):
        for j, cb in enumerate(bank.callbacks):
            code = bytes(cb.code)
            if code in bodies:
                dispatch.append((bodies[code], bank, cb))
                continue
            name = f'bank_{i}_cb_{j}'
            bodies[code] = name
            lines.append(f'static constexpr unsigned char {name}_bytes[] = {{')
            for k in range(0, len(cb.code), 16):
                lines.append('    ' + ', '.join(f'0x{x:02X}' for x in cb.code[k:k+16]) + ',')
            lines += ['};', f'static void {name}(PPCContext& c, uint32_t entry) {{']
            for k in range(0, len(cb.code), 4):
                ins = decode(struct.unpack_from('>I', cb.code, k)[0])
                # The initial adapter intentionally has no direct branches or
                # switch tables. Supplying no FnCtx operations fails closed.
                emitted = emitter.emit(ins, k, object())
                for line in emitted:
                    require('ppc_unimplemented' not in line, 'unsupported emitted operation')
                    if ins.op == 'bcctr':
                        old = f'c.lr = 0x{k+4:X}u;'
                        require(line.count(old) == 1, 'link-register emitter changed')
                        line = line.replace(old, f'c.lr = entry + 0x{k+4:X}u;')
                    lines.append('    ' + line)
            lines.append('}')
            dispatch.append((name, bank, cb))
    lines += ['}', 'bool uc_aems_dispatch(PPCContext& c, uint32_t addr) {',
              '    if (addr < 0x90000000u || addr >= 0x94000000u || (addr & 3)) return false;',
              '    auto probe = [&](bool report) -> bool {']
    for name, bank, cb in dispatch:
        # The total payload size is not executable identity. Preserve the
        # exact code, class pointer and code extent checks, and validate the
        # live bank size before touching its callback bytes.
        lines += [f'        if (addr >= 0x90000000u + 0x{cb.offset:X}u) {{',
                  f'            uint32_t base = addr - 0x{cb.offset:X}u;',
                  f'            if (base <= 0x94000000u - 0x{bank.code_end:X}u &&',
                  '                ld32(base) == 0x41424B43u) {',
                  '                uint32_t size = ld32(base + 0x14);',
                  f'                bool valid_size = size >= 0x{bank.code_end:X}u &&',
                  f'                    size <= 0x{MAX_BANK:X}u && size <= 0x94000000u - base;',
                  f'                bool version = ld32(base + 4) == 0x{bank.version:X}u;',
                  f'                bool count = ld16(base + 10) == {bank.count}u;',
                  f'                bool end = ld32(base + 0x18) == 0x{bank.code_end:X}u;',
                  '                bool record = ld32(base + 0x1c) == 0x5cu;',
                  f'                bool pointer = ld32(base + 0x{cb.record+0x28:X}u) == addr;',
                  '                bool metadata = valid_size && version && count && end && record && pointer;',
                  f'                bool bytes = (metadata || report) && valid_size && std::memcmp(host(addr), {name}_bytes, sizeof {name}_bytes) == 0;',
                  f'                if (!report && metadata && bytes) {{ {name}(c, addr); return true; }}',
                  '                if (report) std::fprintf(stderr,',
                  '                    "UC_AEMS_MISS cb=%s addr=%08X base=%08X version=%d count=%d size=%d end=%d recstart=%d classptr=%d bytes=%d\\n",',
                  f'                    "{name}", (unsigned)addr, (unsigned)base, version, count, valid_size, end, record, pointer, bytes);',
                  '            }', '        }']
    lines += ['        return false;', '    };',
              '    if (probe(false)) return true;',
              '    const char* debug = std::getenv("UC_AEMS_DEBUG");',
              '    if (debug && std::strcmp(debug, "1") == 0) {',
              '        probe(true);',
              '        std::fprintf(stderr, "UC_AEMS_MISS addr=%08X unhandled\\n", (unsigned)addr);',
              '    }', '    return false;', '}', '']
    return '\n'.join(lines)


def patch_core(source):
    require(hashlib.sha256(source).hexdigest() == CORE_SHA, 'unexpected WiiKit core identity')
    text = source.decode('utf-8')
    anchor = 'void ppc_call_indirect(PPCContext& c, uint32_t addr) {'
    require(text.count(anchor) == 1, 'dispatch declaration anchor')
    text = text.replace(anchor, 'extern bool uc_aems_dispatch(PPCContext&, uint32_t);\n' + anchor)
    anchor = '    if (!f) {\n        std::fprintf(stderr, "wiikit: indirect call'
    require(text.count(anchor) == 1, 'missing dispatch anchor')
    return text.replace(anchor, '    if (!f && uc_aems_dispatch(c, addr)) return;\n' + anchor)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--upstream', type=Path, required=True)
    p.add_argument('--bank', type=Path, action='append', required=True,
                   help='relocated bank-XXXXXXXX[-fingerprint].private.bin from private capture')
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    try:
        rt = a.upstream.resolve()
        require(rt.name == 'wiikit', 'upstream directory name')
        sys.path.insert(0, str(rt.parent))
        from wiikit import ppc
        from wiikit.recomp import emit
        banks = []
        for path in a.bank:
            m = re.fullmatch(r'bank-([0-9A-Fa-f]{8})(?:-[0-9A-Fa-f]{16})?\.private\.bin', path.name)
            require(m is not None, 'snapshot base required in filename')
            require(path.stat().st_size <= MAX_BANK, 'oversize snapshot')
            banks.append(parse_bank(path.read_bytes(), int(m[1], 16), ppc.decode))
        core = patch_core((rt/'runtime/core.cpp').read_bytes())
        cpp = generate(banks, ppc.decode, emit)
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out/'aems_native.cpp').write_text(cpp, encoding='utf-8')
        (a.out/'core_aems.cpp').write_text(core, encoding='utf-8')
        print(f'UC_AEMS_AOT banks={len(banks)} callbacks={sum(len(b.callbacks) for b in banks)} '
              f'instructions={sum(len(c.code)//4 for b in banks for c in b.callbacks)}', flush=True)
        return 0
    except (OSError, ValueError, struct.error) as exc:
        print(f'UC_AEMS_FAILED class={type(exc).__name__}', flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
