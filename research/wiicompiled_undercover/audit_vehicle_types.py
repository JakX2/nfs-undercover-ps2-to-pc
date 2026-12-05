#!/usr/bin/env python3
"""Read the original RX9E69 vehicle type table from an uncompressed GLOBALB.BUN."""
import argparse
import json
from pathlib import Path
import re
import struct

TABLE = 0x34600
STRIDE = 0xd0
LIMIT = 64 * 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text_field(raw):
    end = raw.find(b"\0")
    require(end > 0 and not any(raw[end:]), "invalid string padding")
    return raw[:end].decode("ascii")


def parse_types(data):
    require(8 <= len(data) <= LIMIT, "BUN size")
    pos, table = 0, None
    while pos < len(data):
        require(len(data) - pos >= 8, "truncated BUN chunk")
        kind, size = struct.unpack_from("<II", data, pos)
        end = pos + 8 + size
        require(end <= len(data), "BUN chunk extent")
        if kind == TABLE:
            require(table is None, "duplicate type table")
            table = data[pos+8:end]
        pos = end
    require(table is not None, "type table missing")
    require(len(table) >= 8 + STRIDE and table[:8] == b"\x11" * 8,
            "type table padding")
    require((len(table)-8) % STRIDE == 0, "type record extent")
    count = (len(table)-8) // STRIDE
    require(1 <= count <= 256, "type count")
    rows, seen = [], set()
    for i in range(count):
        r = table[8+i*STRIDE:8+(i+1)*STRIDE]
        name, alias = text_field(r[:16]), text_field(r[16:32])
        path = text_field(r[32:64])
        type_id, category = struct.unpack_from("<II", r, 0x90)
        require(re.fullmatch(r"[A-Z0-9_]+", name) is not None and name == alias,
                "type name mismatch")
        require(path == "CARS\\" + name + "\\GEOMETRY.BIN", "type geometry path mismatch")
        require(type_id == i and category in (0, 1, 2), "type ID or class mismatch")
        require(name not in seen, "duplicate type name")
        seen.add(name)
        rows.append(dict(id=type_id, name=name, category=category, geometry=path))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        require(args.source.stat().st_size <= LIMIT, "BUN too large")
        rows = parse_types(args.source.read_bytes())
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(rows, out, indent=2)
        print(f"vehicle_types={len(rows)}")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    main()
