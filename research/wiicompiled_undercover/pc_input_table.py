#!/usr/bin/env python3
"""Read RX9E69 input descriptors from an owner-local DOL; never modify it."""
import argparse
import struct
from pathlib import Path

TABLE = 0x8056DED0
PROMPT_BASE = 0x8058F0B0
JUMP_TABLE = 0x8059F24C


class Dol:
    def __init__(self, data):
        self.data = data
        if len(data) < 0x100:
            raise ValueError('truncated DOL header')
        self.sections = []
        for i in range(18):
            off, addr, size = (self.word_at(p + 4*i) for p in (0, 0x48, 0x90))
            if not size:
                continue
            if off < 0x100 or off + size > len(data) or addr + size > 1 << 32:
                raise ValueError('invalid DOL section')
            if any(addr < end and start < addr + size for start, end, _ in self.sections):
                raise ValueError('overlapping DOL virtual sections')
            self.sections.append((addr, addr + size, off))

    def word_at(self, off):
        return struct.unpack_from('>I', self.data, off)[0]

    def read(self, addr, size):
        for start, end, off in self.sections:
            if start <= addr < end and 0 <= size <= end - addr:
                i = off + addr - start
                return self.data[i:i+size]
        raise ValueError(f'unmapped DOL range {addr:08X}+{size:X}')

    def words(self, addr, n):
        return struct.unpack('>' + 'I'*n, self.read(addr, 4*n))

    def string(self, addr, limit=96):
        out = bytearray()
        for i in range(limit):
            b = self.read(addr+i, 1)[0]
            if not b:
                return out.decode('ascii')
            if not 32 <= b < 127:
                raise ValueError('nonprintable string')
            out.append(b)
        raise ValueError('unterminated string')


def describe(dol):
    # Restrict to the verified title's table layout, not arbitrary binaries.
    targets = dol.words(JUMP_TABLE, 54)
    if not all(0x802CDF18 <= v <= 0x802CEC60 and v % 4 == 0 for v in targets):
        raise ValueError('unexpected input conversion jump table; wrong DOL revision?')
    rows = []
    for i in range(512):
        row = dol.words(TABLE + 16*i, 4)
        device, kind, ident, selector = row
        if not ident:
            break
        rows.append(row)
    else:
        raise ValueError('input table sentinel missing')
    if not rows:
        raise ValueError('empty input descriptor table')
    result = ['index address device kind identifier selector interpretation']
    for i, (device, kind, ident, selector) in enumerate(rows):
        note = 'unknown'
        if kind == 2:
            note = 'classic_mask' if device == 2 else 'remote_mask'
        elif kind == 1 and device == 2:
            note = {0x100001: 'left_trigger', 0x100000: 'right_trigger'}.get(selector, 'unknown_classic_analog')
        elif kind == 0 and selector < len(targets):
            note = f'conversion_{targets[selector]:08X}'
        try:
            name = dol.string(ident)
            if name:
                note += ' identifier_string=' + repr(name)
        except ValueError:
            pass
        result.append(f'{i:3} {TABLE+16*i:08X} {device:08X} {kind:08X} {ident:08X} {selector:08X} {note}')
    result.append('\nPrompt categories (physical string order, not enum order):')
    for i in range(7):
        addr = PROMPT_BASE + 16*i
        result.append(f'{addr:08X} {dol.string(addr, 16)!r}')
    result.append('\nPrompt category dispatch tables:')
    for addr in (0x8058F120, 0x8058F13C):
        result.append(f'{addr:08X} ' + ' '.join(f'{v:08X}' for v in dol.words(addr, 7)))
    return '\n'.join(result)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dol', type=Path)
    args = p.parse_args()
    try:
        print(describe(Dol(args.dol.read_bytes())))
    except (OSError, ValueError, struct.error) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
