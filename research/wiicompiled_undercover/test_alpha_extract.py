import struct
import unittest
import sys
import types
from unittest.mock import patch
import alpha_extract
from alpha_extract import EXPECTED, parse_fst, read_exact


def fixture():
    names = bytearray(b"\0")
    entries = [(0x01000000, 0, 10)]

    def tag(name, directory=False):
        off = len(names)
        names.extend(name.encode("ascii") + b"\0")
        return off | (0x01000000 if directory else 0)

    entries.append((tag("NFS", True), 0, 7))
    for i, name in enumerate(["ZDIR.BIN"] + [f"ZZDATA{j}.BIN" for j in range(4)]):
        entries.append((tag(name), 0x1000 + 100*i, 200))
    for i, name in enumerate(["NfsMWRelease.elf", "NfsMWRelease.dol", "opening.bnr"]):
        entries.append((tag(name), 0x3000 + 100*i, 200))
    return b"".join(struct.pack(">III", *item) for item in entries) + bytes(names)


class ExtractionTests(unittest.TestCase):
    def test_rvz_dispatch(self):
        compression = types.ModuleType("compression")
        compression.zstd = object()
        with patch.dict(sys.modules, {"compression": compression}), patch.object(alpha_extract, "extract") as extract:
            with patch.object(sys, "argv", ["alpha_extract.py", "--image", "game.RVZ", "--out", "disc"]):
                self.assertEqual(alpha_extract.main(), 0)
                extract.assert_called_once()
                self.assertEqual(extract.call_args.args[0].suffix, ".RVZ")

    def test_exact_fst(self):
        fst = fixture()
        self.assertEqual(len(fst), 228)
        entries = parse_fst(fst, 0x100000)
        self.assertEqual(set(entries), EXPECTED)
        self.assertEqual(entries["NFS/ZDIR.BIN"], (0x4000, 200))

    def test_bad_directory_and_path(self):
        fst = fixture()
        with self.assertRaises(ValueError):
            parse_fst(fst.replace(b"NFS\0", b"../\0"), 0x100000)
        with self.assertRaises(ValueError):
            parse_fst(fst.replace(b"ZDIR.BIN\0", b"../a.bin\0"), 0x100000)

    def test_bad_extent(self):
        with self.assertRaises(ValueError):
            parse_fst(fixture(), 100)

    def test_bad_root(self):
        fst = bytearray(fixture())
        struct.pack_into(">I", fst, 8, 999)
        with self.assertRaises(ValueError):
            parse_fst(bytes(fst), 0x100000)

    def test_short_reads(self):
        class Volume:
            def read(self, offset, size):
                return b"x" * max(0, size - 1)
        with self.assertRaises(ValueError):
            read_exact(Volume(), 0, 4, 10)
        with self.assertRaises(ValueError):
            read_exact(Volume(), 8, 4, 10)


if __name__ == "__main__":
    unittest.main()
