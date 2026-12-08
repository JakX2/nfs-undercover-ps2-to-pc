#!/usr/bin/env python3
"""Extract only the supported RX9E69 DATA partition, from the owner's image."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import struct
import sys
import io
import shutil
import tempfile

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
        require(len(volume.ticket) == 0x2a4 and 0x1e4 <= len(volume.tmd) <= 32 * 1024**2, "Invalid DATA ticket/TMD")
        require(shutil.disk_usage(out.parent).free >= sum(size for _, size in entries.values()) + len(dol) + len(app) + 1024**2, "Insufficient disk space")
        out.mkdir()
        disc.seek(0)
        header = disc.read(0x100)
        disc.seek(0x4e000)
        region = disc.read(0x20)
        require(len(header) == 0x100 and len(region) == 0x20, "Truncated disc header/region")
        write_new(out / "disc/header.bin", header)
        write_new(out / "disc/region.bin", region)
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


def dependencies():
    # WiiKit's pinned RVZ reader supports Python 3.14 zstd by default.
    # Supply a bounded zstandard adapter for the frozen CPython 3.12 build.
    from wiikit import disc, rvz, aes
    import zstandard
    if aes._AES is None:
        raise RuntimeError('Missing accelerated AES backend')
    class Zstd:
        @staticmethod
        def decompress(data):
            with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(data)) as reader:
                out = reader.read(128 * 1024 * 1024 + 1)
            if len(out) > 128 * 1024 * 1024:
                raise ValueError('Oversized RVZ decompression block')
            return out
    rvz._zstd = Zstd
    return disc, rvz, aes, zstandard


def validate_folder(root):
    root = root.resolve(strict=True)
    require(root.is_dir(), "Select the extracted DATA partition folder")
    validate_disc(root)
    require((root / "sys/boot.bin").read_bytes()[:6] == b"RX9E69", "Expected RX9E69")
    require((root / "sys/fst.bin").stat().st_size == 228, "Unsupported FST size")
    parse_fst((root / "sys/fst.bin").read_bytes(), 8 * 1024**3)
    paths = ["sys/" + n for n in ("boot.bin", "bi2.bin", "apploader.img", "main.dol", "fst.bin")]
    paths += ["files/" + n for n in sorted(EXPECTED)]
    paths += ["ticket.bin", "tmd.bin"]
    for name in ("disc/header.bin", "disc/region.bin"):
        if (root / name).exists():
            paths.append(name)
    for name in paths:
        f = root / name
        require(f.resolve() == f and f.is_file(), "Missing or redirected file: " + name)
    require((root / "ticket.bin").stat().st_size == 0x2a4, "Missing or invalid DATA ticket")
    require(0x1e4 <= (root / "tmd.bin").stat().st_size <= 32 * 1024**2, "Missing or invalid DATA TMD")
    with (root / "files/NfsMWRelease.elf").open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == ELF_SHA, "Original ELF mismatch")
    for name, length in (("disc/header.bin", 0x100), ("disc/region.bin", 0x20)):
        if name in paths:
            require((root / name).stat().st_size == length, "Invalid " + name)
    return paths


def import_data(source, destination):
    source = source.resolve(strict=True)
    require(not destination.is_symlink(), "Redirected destination")
    destination = destination.resolve()
    require(not destination.exists() and not destination.is_symlink(), "Destination already exists; preserve or rename it first")
    require(source != destination and destination not in source.parents and source not in destination.parents,
            "Source and destination must be separate")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".uc-import-", dir=destination.parent) as temp:
        staging = Path(temp) / "disc"
        if source.is_dir():
            paths = validate_folder(source)
            require(shutil.disk_usage(staging.parent).free >= sum((source / n).stat().st_size for n in paths), "Insufficient disk space")
            for name in paths:
                target = staging / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / name, target)
                print("Imported " + name, flush=True)
        else:
            require(source.suffix.lower() in IMAGE_SUFFIXES, "Select ISO, WBFS or RVZ")
            dependencies()
            extract(source, staging)
        validate_folder(staging)
        require(not destination.exists(), "Destination appeared during import")
        staging.rename(destination)
    print("UC_DISC_IMPORT_OK", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path)
    parser.add_argument("destination", nargs="?", type=Path)
    parser.add_argument("--validate-only", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            disc, rvz, aes, zstd = dependencies()
            data = b"Undercover extractor test"
            require(rvz._zstd.decompress(zstd.ZstdCompressor().compress(data)) == data, "Zstd self-test failed")
            require(aes.cbc_decrypt(bytes(16), bytes(16), bytes.fromhex("66e94bd4ef8a2c3b884cfa59ca342b2e")) == bytes(16), "AES self-test failed")
            print("UC_DISC_IMPORT_SELF_TEST_OK")
        elif args.validate_only:
            validate_folder(args.validate_only)
            print("UC_DISC_VERIFIED")
        else:
            require(args.source is not None and args.destination is not None, "Supply source and new destination")
            import_data(args.source, args.destination)
        return 0
    except Exception as exc:
        print("UC_DISC_IMPORT_FAILED:", exc, file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
