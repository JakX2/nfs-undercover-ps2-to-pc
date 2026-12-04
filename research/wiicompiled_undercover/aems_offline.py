#!/usr/bin/env python3
"""Owner-local AOT discovery of raw RX9E69 ABKC banks in NFS archives.

Resolve only the observed function fixups using the pinned DOL's import
array. Reuse the strict snapshot parser and exact live-code dispatch guards.
Never modify or inject game data. Generated code is owner-private.
"""
from __future__ import annotations

import argparse
import hashlib
import mmap
from pathlib import Path
import struct
import sys

from aems_bank import (MAX_BANK, MEM2_BEGIN, generate, parse_bank, patch_core,
                       require)

DOL_SHA = '16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4'
IMPORT_TABLE = 0x805f80e8
IMPORT_COUNT = 39


def u32(data, off):
    return struct.unpack_from('>I', data, off)[0]


def u16(data, off):
    return struct.unpack_from('>H', data, off)[0]


def import_table(dol):
    require(hashlib.sha256(dol).hexdigest() == DOL_SHA, 'unexpected DOL identity')
    sections = []
    for i in range(18):
        offset, address, size = (u32(dol, x+4*i) for x in (0, 0x48, 0x90))
        if size:
            require(offset <= len(dol)-size, 'DOL section extent')
            sections.append((offset, address, size, i < 7))
    for offset, addr, size, _ in sections:
        if addr <= IMPORT_TABLE <= addr+size-4*IMPORT_COUNT:
            imports = struct.unpack_from(f'>{IMPORT_COUNT}I', dol, offset+IMPORT_TABLE-addr)
            require(all(x % 4 == 0 and any(t and a <= x <= a+s-4
                        for _, a, s, t in sections) for x in imports), 'import outside text')
            return imports
    raise ValueError('import table outside DOL')


def header_at(data, pos):
    if pos < 0 or pos > len(data)-0x5c:
        return None
    if data[pos:pos+4] != b'ABKC' or u32(data, pos+4) != 0x01010202:
        return None
    size, end, record = struct.unpack_from('>III', data, pos+0x14)
    count = u16(data, pos+10)
    if not (0x5c <= size <= MAX_BANK and pos <= len(data)-size and
            record == 0x5c and record < end <= size and end % 4 == 0 and
            1 <= count <= 1024):
        return None
    return size


def relocate_raw(data, imports, decode):
    require(header_at(data, 0) == len(data), 'raw ABKC header')
    b = bytearray(data)
    end = u32(b, 0x18)
    start, stop = u32(b, 0x30), u32(b, 0x34)
    require(end <= start <= len(b)-4 and start+4 <= stop <= len(b), 'fixup table extent')
    count = u32(b, start)
    require(start+4+4*count == stop, 'fixup count mismatch')
    seen = set()
    for i in range(count):
        off = u32(b, start+4+4*i)
        require(off >= 2 and off % 4 == 2 and off+6 <= end and
                off not in seen and off-4 not in seen and off+4 not in seen,
                'invalid or overlapping function fixup')
        seen.add(off)
        hi, lo = u32(b, off-2), u32(b, off+2)
        reg = (hi >> 21) & 31
        # Resolver patches two adjacent 16-bit immediates: lis rN; ori rN,rN.
        require(hi >> 26 == 15 and (hi >> 16) & 31 == 0 and
                lo >> 26 == 24 and (lo >> 21) & 31 == reg and (lo >> 16) & 31 == reg,
                'unexpected function fixup instructions')
        idx = ((hi & 0xffff) << 16) | (lo & 0xffff)
        require(idx < len(imports), 'function import index')
        ptr = imports[idx]
        struct.pack_into('>H', b, off, ptr >> 16)
        struct.pack_into('>H', b, off+4, ptr & 0xffff)
    record = 0x5c
    for _ in range(u16(b, 10)):
        require(record+0x3c <= end, 'raw class extent')
        cb = u32(b, record+0x28)
        require(cb < end, 'raw class callback pointer')
        struct.pack_into('>I', b, record+0x28, MEM2_BEGIN+cb)
        record += 0x3c + 4*(b[record+0x24]+b[record+0x27])
    # Only the native generator uses this temporary base. Original loading and
    # all unrelated class/data fixups remain the game's responsibility.
    return parse_bank(bytes(b), MEM2_BEGIN, decode), count


def discover(paths, imports, decode):
    banks, seen = [], set()
    total, candidates, fixups = 0, 0, 0
    for path in paths:
        with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
            pos = 0
            while (at := data.find(b'ABKC', pos)) != -1:
                pos = at+4
                total += 1
                size = header_at(data, at)
                if size is None:
                    continue
                candidates += 1
                raw = data[at:at+size]
                identity = hashlib.sha256(raw).digest()
                if identity in seen:
                    continue
                bank, count = relocate_raw(raw, imports, decode)
                seen.add(identity)
                banks.append(bank)
                fixups += count
    require(bool(banks), 'no matching ABKC banks')
    return banks, total, candidates, fixups


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--upstream', type=Path, required=True)
    p.add_argument('--disc-root', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    try:
        rt = a.upstream.resolve()
        require(rt.name == 'wiikit', 'upstream directory name')
        sys.path.insert(0, str(rt.parent))
        from wiikit import ppc
        from wiikit.recomp import emit
        core = patch_core((rt/'runtime/core.cpp').read_bytes())
        imports = import_table((a.disc_root/'sys/main.dol').read_bytes())
        paths = [a.disc_root/'files/NFS'/f'ZZDATA{i}.BIN' for i in range(4)]
        banks, magic, candidates, fixups = discover(paths, imports, ppc.decode)
        callbacks = [c for b in banks for c in b.callbacks]
        cpp = generate(banks, ppc.decode, emit)
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out/'aems_native.cpp').write_text(cpp, encoding='utf-8')
        (a.out/'core_aems.cpp').write_text(core, encoding='utf-8')
        print(f'UC_AEMS_OFFLINE magic={magic} candidates={candidates} banks={len(banks)} '
              f'callbacks={len(callbacks)} unique_code={len({c.code for c in callbacks})} '
              f'instructions={sum(len(c.code)//4 for c in callbacks)} fixups={fixups}', flush=True)
        return 0
    except (OSError, ValueError, struct.error) as exc:
        # Never print proprietary bytes or generated source.
        print(f'UC_AEMS_OFFLINE_FAILED class={type(exc).__name__} '
              f'reason={str(exc) if isinstance(exc, ValueError) else "io_or_format"}', flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
