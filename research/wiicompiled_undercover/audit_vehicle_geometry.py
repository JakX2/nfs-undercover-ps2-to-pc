#!/usr/bin/env python3
"""Read-only RX9E69 geometry inventory. No game assets are written or decoded.

Input: extracted CARS directories or ZIP archives. Extract 7z privately first.
Output: JSON with model hashes, declared decoded sizes, and name provenance.
Compressed names are hash probes, not decoded-name verification.
"""
import argparse
import json
from pathlib import Path
import re
import struct
import zipfile

LIMIT = 64 * 1024 * 1024
ROOT, META, MODEL, WRAP = 0x80134000, 0x80134001, 0x80134010, 0x55441122


def require(ok, message):
    if not ok:
        raise ValueError(message)


def words(data, pos, count):
    require(0 <= pos <= len(data) - 4 * count, "truncated words")
    return struct.unpack_from("<" + "I" * count, data, pos)


def chunks(data, start, end):
    require(0 <= start <= end <= len(data), "chunk extent")
    while start < end:
        require(end - start >= 8, "truncated chunk")
        kind, length = words(data, start, 2)
        stop = start + 8 + length
        require(stop <= end, "chunk crosses container")
        yield kind, start + 8, stop
        start = stop


def name_hash(name):
    h = 0xffffffff
    for ch in name.upper().encode("ascii"):
        h = (h * 33 + ch) & 0xffffffff
    return h


def raw_name(data, offset, length, keys):
    kind, size = words(data, offset, 2)
    require(kind == MODEL and size + 8 == length, "raw model extent")
    # Model metadata is the first child. Search only within that child.
    kind, size = words(data, offset + 8, 2)
    require(kind == 0x00134011 and size <= length - 16, "model metadata extent")
    found = {m.group().decode("ascii") for m in re.finditer(rb"[A-Za-z0-9_]{3,}", data[offset+16:offset+16+size])
             if name_hash(m.group().decode("ascii")) in keys}
    require(len(found) == 1, "missing or ambiguous raw model name")
    return found.pop()


def wrapped(data, offset, packed, decoded):
    end, spans = offset + packed, []
    pos = offset
    while pos < end:
        require(end - pos >= 24, "truncated wrapper")
        magic, size, stored, dest, rel, _ = words(data, pos, 6)
        require(magic == WRAP and 40 <= stored <= end-pos and rel == pos-offset,
                "invalid wrapper extent")
        require(0 < size <= decoded and dest <= decoded-size, "wrapper destination")
        tag = data[pos+24:pos+28]
        require(tag in (b"JDLZ", b"HUFF", b"RAWW"), "unknown wrapper codec")
        require(data[pos+28:pos+32] == (b"\x02\x10\0\0" if tag == b"JDLZ" else b"\x01\x10\0\0"), "unknown codec version")
        raw_size, comp_size = words(data, pos+32, 2)
        require(raw_size == size and (0 if tag == b"JDLZ" else 16)+comp_size <= stored-24,
                "codec extent")
        require(comp_size >= (16 if tag == b"JDLZ" else 1), "empty codec payload")
        require(tag != b"RAWW" or comp_size == size, "RAWW size mismatch")
        spans.append((dest, dest+size))
        pos += stored
    cursor = 0
    for lo, hi in sorted(spans):
        require(lo == cursor, "wrapper overlap or gap")
        cursor = hi
    require(cursor == decoded, "incomplete decoded coverage")
    return len(spans)


def audit(data, family, names=()):
    require(24 <= len(data) <= LIMIT, "container size")
    kind, length = words(data, 0, 2)
    require(kind == ROOT and length <= len(data)-8, "root extent")
    end = length + 8
    require(all(kind == 0 for kind, _, _ in chunks(data, end, len(data))), "unexpected trailing chunk")
    # Both original layouts begin with padding, then metadata.
    kind, mlen = words(data, 16, 2)
    require(kind == META and mlen <= end-24, "metadata extent")
    tables = {}
    for kind, lo, hi in chunks(data, 24, 24+mlen):
        if kind in (0x134003, 0x134004):
            require(kind not in tables, "duplicate index")
            tables[kind] = data[lo:hi]
    require(0x134003 in tables and len(tables[0x134003]) % 8 == 0, "hash table")
    keys = [x[0] for x in struct.iter_unpack("<2I", tables[0x134003])]
    require(len(keys) == len(set(keys)), "duplicate model hash")
    keys = set(keys)
    probes = {}
    for stem in ("BASE", "KIT00_BODY", "KIT00_DAMAGE0_BODY", "KIT00_DAMAGE1_BODY", "KIT00_FRONT_TIRE"):
        for lod in "ABCDE":
            name = family + "_" + stem + "_" + lod
            probes.setdefault(name_hash(name), set()).add(name)
    for name in names:
        probes.setdefault(name_hash(name), set()).add(name.upper())
    rows = {}
    def add(h, offset, packed, decoded, storage, blocks, name=None):
        require(h in keys and h not in rows, "unexpected or duplicate model")
        candidates = sorted(probes.get(h, ()))
        rows[h] = dict(hash=f"{h:08X}", offset=offset, packed_bytes=packed,
                       decoded_bytes=decoded, storage=storage, blocks=blocks,
                       name=name, name_provenance="raw_verified" if name else "unresolved",
                       hash_candidates=candidates)
    if 0x134004 in tables:
        table = tables[0x134004]
        require(len(table) % 24 == 0, "offset table extent")
        spans = []
        for h, off, packed, decoded, _, _ in struct.iter_unpack("<6I", table):
            require(24+mlen <= off and 8 <= packed <= end-off and 8 <= decoded <= LIMIT,
                    "indexed model extent")
            spans.append((off, off+packed))
            tag, = words(data, off, 1)
            if tag == MODEL:
                require(packed == decoded, "raw size mismatch")
                add(h, off, packed, decoded, "raw", 0, raw_name(data, off, packed, {h}))
            else:
                add(h, off, packed, decoded, "wrapped", wrapped(data, off, packed, decoded))
        last = 24+mlen
        for lo, hi in sorted(spans):
            require(lo >= last, "overlapping indexed models")
            last = hi
    else:
        for kind, lo, hi in chunks(data, 24+mlen, end):
            if kind == MODEL:
                name = raw_name(data, lo-8, hi-lo+8, keys)
                add(name_hash(name), lo-8, hi-lo+8, hi-lo+8, "raw", 0, name)
            else:
                require(kind == 0, "unexpected sequential chunk")
    require(set(rows) == keys, "index/model key mismatch")
    return [rows[h] for h in sorted(rows)]


def inputs(path):
    if path.is_dir():
        for item in sorted(path.rglob("GEOMETRY.BIN")):
            require(item.stat().st_size <= LIMIT, "input too large")
            yield item.relative_to(path).as_posix(), item.read_bytes()
    else:
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if Path(info.filename).name.upper() == "GEOMETRY.BIN":
                    require(info.file_size <= LIMIT, "input too large")
                    yield info.filename, archive.read(info)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path)
    parser.add_argument("--name", action="append", default=[])
    parser.add_argument("--hash", action="append", default=[], type=lambda x: int(x, 16))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = {"containers": [], "errors": [], "matches": []}
    for source in args.sources:
        for entry, data in inputs(source):
            family = Path(entry).parent.name.upper()
            try:
                rows = audit(data, family, args.name)
                report["containers"].append(dict(source=str(source), entry=entry, models=rows))
                for row in rows:
                    if int(row["hash"], 16) in args.hash or any(n.upper() in row["hash_candidates"] for n in args.name):
                        report["matches"].append(dict(entry=entry, **row))
            except ValueError as exc:
                report["errors"].append(dict(entry=entry, error=str(exc)))
    # Never overwrite existing files (including source archives).
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2)
    print(f'containers={len(report["containers"])} models={sum(len(c["models"]) for c in report["containers"])} errors={len(report["errors"])} matches={len(report["matches"])}')
    return int(bool(report["errors"]) or not report["containers"])


if __name__ == "__main__":
    raise SystemExit(main())
