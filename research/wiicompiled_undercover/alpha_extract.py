#!/usr/bin/env python3
"""Extract only the supported RX9E69 DATA partition, from the owner's image."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import struct
import sys

from wiikit_boot import DOL_SHA, validate_disc

ELF_SHA = "fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0"
EXPECTED = {"NfsMWRelease.elf", "NfsMWRelease.dol", "opening.bnr",
            "NFS/ZDIR.BIN", *("NFS/ZZDATA%d.BIN" % i for i in range(4))}
CHUNK = 0x3e0000
IMAGE_SUFFIXES = (".iso", ".wbfs", ".rvz")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse_fst(fst, limit):
    """Bounded parser for this exact disc layout; no arbitrary output paths."""
    require(len(fst) == 228, "Unsupported FST size")
    tag, parent, total = struct.unpack_from(">III", fst)
    require(tag == 0x01000000 and parent == 0 and total == 10, "Unsupported FST root")
    names = fst[total * 12:]
    entries = {}
    directory_end = 0
    directory_seen = False
    for i in range(1, total):
        tag, a, b = struct.unpack_from(">III", fst, i * 12)
        off = tag & 0xffffff
        stop = names.find(b"\0", off)
        require(0 <= off < len(names) and stop > off, "Invalid FST name")
        name = names[off:stop].decode("ascii")
        kind = tag >> 24
        if kind == 1:
            require(not directory_seen and name == "NFS" and a == 0 and i < b <= total,
                    "Unexpected FST directory")
            directory_seen = True
            directory_end = b
            continue
        require(kind == 0, "Invalid FST file type")
        path = ("NFS/" if i < directory_end else "") + name
        require(path in EXPECTED and path not in entries, "Unexpected FST file")
        offset = a << 2
        require(b > 0 and offset <= limit and b <= limit - offset, "Invalid file extent")
        entries[path] = (offset, b)
    require(set(entries) == EXPECTED and directory_seen, "Missing original files")
    require(sum(size for _, size in entries.values()) < 4 * 1024**3, "Unexpected extraction size")
    return entries


def read_exact(volume, offset, size, limit):
    require(0 <= offset <= limit and 0 <= size <= limit - offset, "Invalid partition extent")
    data = volume.read(offset, size)
    require(len(data) == size, "Truncated disc image")
    return data


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)


def extract(image, out):
    from wiikit.disc import open_partition, Partition
    require(not out.exists() and not out.is_symlink(), "Extraction destination already exists")
    disc, volume = open_partition(str(image), "DATA")
    try:
        require(isinstance(volume, Partition), "Wii DATA partition required")
        limit = (volume.data_size // 0x8000) * 0x7c00
        boot = read_exact(volume, 0, 0x440, limit)
        require(boot[:6] == b"RX9E69" and boot[0x18:0x1c] == b"\x5d\x1c\x9e\xa3",
                "Only the matching NTSC-U Wii disc is supported")
        dol_off, fst_off, fst_words = struct.unpack_from(">III", boot, 0x420)
        dol_off *= 4
        fst_off *= 4
        require(fst_words * 4 == 228, "Unsupported FST size")
        fst = read_exact(volume, fst_off, 228, limit)
        entries = parse_fst(fst, limit)
        dol_head = read_exact(volume, dol_off, 0x100, limit)
        offsets = struct.unpack_from(">18I", dol_head, 0)
        sizes = struct.unpack_from(">18I", dol_head, 0x90)
        dol_size = max((a + b for a, b in zip(offsets, sizes) if b), default=0)
        require(0x100 <= dol_size <= 32 * 1024**2, "Unsupported DOL extent")
        dol = read_exact(volume, dol_off, dol_size, limit)
        require(hashlib.sha256(dol).hexdigest() == DOL_SHA, "Original DOL mismatch")
        elf_off, elf_size = entries["NfsMWRelease.elf"]
        require(elf_size == 11151296, "Original ELF size mismatch")
        elf = read_exact(volume, elf_off, elf_size, limit)
        require(hashlib.sha256(elf).hexdigest() == ELF_SHA, "Original ELF mismatch")
        app_head = read_exact(volume, 0x2440, 0x20, limit)
        app_size = 0x20 + sum(struct.unpack_from(">II", app_head, 0x14))
        require(app_size <= 16 * 1024**2, "Invalid apploader extent")
        app = read_exact(volume, 0x2440, app_size, limit)
        out.mkdir()
        disc.seek(0)
        write_new(out / "disc/header.bin", disc.read(0x100))
        disc.seek(0x4e000)
        write_new(out / "disc/region.bin", disc.read(0x20))
        for name, data in {"sys/boot.bin": boot, "sys/main.dol": dol, "sys/fst.bin": fst,
                           "sys/bi2.bin": read_exact(volume, 0x440, 0x2000, limit),
                           "sys/apploader.img": app, "ticket.bin": volume.ticket,
                           "tmd.bin": volume.tmd}.items():
            write_new(out / name, data)
        for name, (offset, size) in entries.items():
            path = out / "files" / name
            if name == "NfsMWRelease.elf":
                write_new(path, elf)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as f:
                    for pos in range(0, size, CHUNK):
                        f.write(read_exact(volume, offset + pos, min(CHUNK, size - pos), limit))
            print("Extracted " + name, flush=True)
        validate_disc(out)
        print("Original disc validation passed.", flush=True)
    finally:
        close = getattr(disc, "close", None)
        if close:
            close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        require(args.image.suffix.lower() in IMAGE_SUFFIXES, "Select an ISO, WBFS or RVZ image")
        if args.image.suffix.lower() == ".rvz":
            try:
                from compression import zstd  # noqa: F401
            except ImportError as exc:
                raise ValueError("RVZ support requires Python 3.14 with compression.zstd; update the CLANG64 toolchain") from exc
        extract(args.image.resolve(), args.out.resolve())
        return 0
    except (OSError, ValueError, UnicodeError, struct.error, IndexError) as exc:
        print("Extraction failed:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
