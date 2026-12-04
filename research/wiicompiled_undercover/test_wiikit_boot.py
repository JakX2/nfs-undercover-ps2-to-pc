import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
from wiikit_boot import validate_disc, counters


def fixture(root, name=b"asset.bin", payload=b"data"):
    (root / "sys").mkdir()
    (root / "files").mkdir()
    dol = b"synthetic dol"
    fst = struct.pack(">IIIIII", 0x01000000, 0, 2, 0, 1, len(payload)) + name + b"\0"
    fst += bytes((-len(fst)) % 4)
    boot = bytearray(0x440)
    struct.pack_into(">I", boot, 0x18, 0x5D1C9EA3)
    struct.pack_into(">II", boot, 0x428, len(fst)//4, len(fst)//4)
    for key, value in {"boot.bin": boot, "bi2.bin": bytes(0x2000), "apploader.img": bytes(32),
                       "main.dol": dol, "fst.bin": fst}.items():
        (root / "sys" / key).write_bytes(value)
    (root / "files" / "asset.bin").write_bytes(payload)
    return hashlib.sha256(dol).hexdigest()


class BootTests(unittest.TestCase):
    def test_disc_identity_and_file_size(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sha = fixture(root)
            self.assertEqual(validate_disc(root, sha)["bytes"], 4)
            (root / "files/asset.bin").write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "disc_member_size_mismatch"):
                validate_disc(root, sha)

    def test_dol_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            fixture(root)
            with self.assertRaisesRegex(ValueError, "disc_dol_identity_mismatch"):
                validate_disc(root)

    def test_traversal_and_windows_device_refused(self):
        for name in (b"../evil", b"CON.txt"):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                sha = fixture(root, name=name)
                with self.assertRaisesRegex(ValueError, "unsafe_"):
                    validate_disc(root, sha)

    def test_counters_distinguish_zero_and_guest_frames(self):
        self.assertEqual(counters("")["guest_frames"], 0)
        gx = "gx: 20 commands, 4 draws (12 vertices), 2 display lists, 1 EFB copies (1 frames), 0 draw-done"
        video = "video: 1 frames, 2 presents, 4 draws, 1 programs"
        self.assertEqual(counters(gx)["guest_frames"], 1)
        self.assertEqual(counters(gx + "\n" + video)["presents"], 2)
        with self.assertRaisesRegex(ValueError, "duplicate_summary"):
            counters(gx + "\n" + gx)

if __name__ == "__main__":
    unittest.main()
