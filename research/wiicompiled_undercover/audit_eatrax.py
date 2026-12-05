"""Read-only RX9E69 EA Trax record and owner-local symbol audit."""
import argparse
import collections
import csv
import hashlib
import pathlib
import re
import struct

ATTR_SHA = 'ab6f05ea142785862eb8b33fa6961ec9df7e9484c69b630a70709394ed04b070'
DOL_SHA = '16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4'
PATTERN = re.compile(r'eatrax|jukebox|music|soundtrack|songplayability|MessageCarClassUpdate|MessageRoamStart', re.I)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records(data, base, strings_end, ptr, end):
    require(0 <= base <= strings_end <= ptr <= end <= len(data), 'bad bounds')
    names = {m.start(): m.group()[:-1].decode().upper() for m in
             re.finditer(rb'MUSIC_(?:SONG|ARTIST|CD)_\d+\x00', data[base:strings_end], re.I)}
    refs = collections.defaultdict(list)
    for pos in range(ptr, end - 11, 12):
        src, kind, dst = struct.unpack_from('>III', data, pos)
        if kind == 0x30001 and dst in names:
            name = names[dst]
            refs[int(name.rsplit('_', 1)[1])].append((base + src, name.split('_')[1]))
    require(set(refs) == set(range(1, 31)), 'missing or unexpected song number')
    rows = []
    for n, items in sorted(refs.items()):
        items.sort()
        require(len(items) == 3 and {k for _, k in items} == {'SONG', 'ARTIST', 'CD'}, 'bad label references')
        start = items[0][0] - 4
        require(strings_end <= start and start + 36 <= ptr, 'bad record extent')
        require([a-start for a, _ in items] == [4, 12, 20], 'bad label stride')
        fields = struct.unpack_from('>9I', data, start)
        require(fields[1] == fields[3] == fields[5] == 0, 'nonzero serialized pointer')
        require(fields[6] >> 24 == 1 and fields[7] == 3 and fields[8] in (1, 2, 3), 'unexpected trailing fields')
        rows.append((n, start, fields[6], fields[7], fields[8], '/'.join(k for _, k in items)))
    starts = sorted(r[1] for r in rows)
    require(starts == list(range(starts[0], starts[0]+30*36, 36)), 'noncontiguous records')
    require(len({r[2] for r in rows}) == 30, 'duplicate event candidate')
    require(collections.Counter(r[4] for r in rows) == {1:10, 2:10, 3:10}, 'unexpected group counts')
    return rows


def audit_attributes(data):
    require(hashlib.sha256(data).hexdigest() == ATTR_SHA, 'unsupported ATTRIBUTES.BIN')
    require(data[:4] == b'VPAK' and data[0x80:0x84] == b'StrE' and data[0xe6c90:0xe6c94] == b'PtrN', 'unexpected VPAK layout')
    return records(data, 0x80, 0xc1b0, 0xe6c98, 0x10b500)


def symbol_candidates(path, dol):
    require(hashlib.sha256(dol).hexdigest() == DOL_SHA, 'unsupported original DOL')
    offsets = struct.unpack_from('>7I', dol, 0)
    addresses = struct.unpack_from('>7I', dol, 0x48)
    sizes = struct.unpack_from('>7I', dol, 0x90)
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        require({'addr','size','type','name','demangled'} <= set(reader.fieldnames or []), 'unexpected symbols.tsv header')
        for row in reader:
            if row['type'] != '2' or not PATTERN.search(row['name']+' '+row['demangled']):
                continue
            addr, size = int(row['addr'], 16), int(row['size'])
            if addr % 4 or size <= 0 or size % 4:
                continue
            for off, va, length in zip(offsets, addresses, sizes):
                if va <= addr and addr + size <= va + length:
                    start = off + addr-va
                    raw = dol[start:start+size]
                    require(len(raw)==size, 'truncated text segment')
                    yield f'{addr:08X}\t{size}\t{hashlib.sha256(raw).hexdigest()}\t{row["demangled"]}'
                    break


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--attributes', type=pathlib.Path)
    p.add_argument('--memory-file', type=pathlib.Path)
    p.add_argument('--symbols', type=pathlib.Path)
    p.add_argument('--dol', type=pathlib.Path)
    a = p.parse_args()
    if not a.attributes and not a.symbols:
        p.error('provide attributes or symbols')
    if a.attributes:
        data = a.attributes.read_bytes()
        rows = audit_attributes(data)
        if a.memory_file:
            require(a.memory_file.read_bytes()[0x3a0:0x3a0+len(data)] == data, 'embedded copy differs')
        print('song\trecord_offset\tevent_candidate\tfield_1c\tgroup_candidate\tlabel_order')
        for n,start,event,f,g,order in rows:
            print(f'{n}\t{start:08X}\t{event:08X}\t{f}\t{g}\t{order}')
    if a.symbols:
        if not a.dol:
            p.error('--symbols requires --dol')
        print('address\tbytes\ttext_sha256\tsymbol_candidate')
        for row in symbol_candidates(a.symbols, a.dol.read_bytes()):
            print(row)


if __name__ == '__main__':
    main()
