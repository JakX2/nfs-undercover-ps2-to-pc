"""Original-free tests for offline installer staging and import publication."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import build_offline_installer as pkg
import offline_disc_import as imp


class OfflineInstallerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.game = self.root / "game"
        self.runtime = self.root / "runtime"
        self.system = self.root / "system"
        self.here = self.root / "source"
        self.payload = self.root / "payload"
        self.exe = self.put("game/nfs-pgo-all.exe", b"synthetic executable")
        self.extractor = self.put("helper/uc-disc-import.exe")
        self.put("helper/EXTRACTOR-LICENSES.txt")
        self.put("game/build-work/generated/symbols.tsv")
        for n in pkg.LAUNCHER + ("offline_start.ps1", "undercover_pc.ini", "third_party/smaa/LICENSE.txt"):
            self.put("source/" + n)
        for n, length in pkg.ART.items():
            self.put("game/" + n, bytes(length))
        self.put("game/undercover_keyboard_v4.rgba", bytes(349524))
        self.put("game/undercover_pc_prompts.rgba", bytes(49140))
        self.put("game/disc/files/private.dat")
        self.put("game/nand-integrated/save")
        self.put("runtime/sdl3.dll")
        self.put("runtime/libc++.dll")
        self.put("system/kernel32.dll")
        self.put("runtime/unrelated.dll")

    def put(self, rel, data=b"fixture"):
        file = self.root / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
        return file

    def imports(self, image):
        if image.name == "nfs.exe":
            return {"sdl3.dll", "kernel32.dll"}
        if image.name == "sdl3.dll":
            return {"libc++.dll"}
        return set()

    def prepare(self):
        return pkg.prepare(self.game, self.exe, self.extractor, self.payload,
                           self.runtime, self.system, self.imports, self.here)

    def test_exact_executable_and_allowlist(self):
        sha = self.prepare()
        self.assertEqual(sha, hashlib.sha256(self.exe.read_bytes()).hexdigest())
        self.assertEqual((self.payload / "build-integrated/nfs.exe").read_bytes(),
                         self.exe.read_bytes())
        self.assertEqual({f.name for f in (self.payload / "build-integrated").glob("*.dll")},
                         {"sdl3.dll", "libc++.dll"})
        self.assertFalse((self.payload / "disc").exists())
        self.assertFalse((self.payload / "nand-integrated").exists())
        self.assertIn(b"-PlayNow", (self.payload / "Play Undercover.cmd").read_bytes())
        self.assertNotIn(b"-PlayNow", (self.payload / "Undercover Settings.cmd").read_bytes())
        with self.assertRaises(ValueError):
            self.prepare()

    def test_missing_dependency_no_publication(self):
        (self.runtime / "libc++.dll").unlink()
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse(self.payload.exists())

    def test_folder_import_atomic_and_non_overwrite(self):
        source = self.root / "original"
        self.put("original/sys/main.dol")
        self.put("original/unrelated")
        dest = self.root / "installed/disc"
        with patch.object(imp, "validate_folder", return_value=["sys/main.dol"]):
            imp.import_data(source, dest)
            self.assertEqual((dest / "sys/main.dol").read_bytes(), b"fixture")
            self.assertFalse((dest / "unrelated").exists())
            with self.assertRaises(ValueError):
                imp.import_data(source, dest)

    def test_failed_validation_no_publication(self):
        source = self.root / "original"
        self.put("original/sys/main.dol")
        dest = self.root / "installed/disc"
        with patch.object(imp, "validate_folder", side_effect=[["sys/main.dol"], ValueError("invalid")]):
            with self.assertRaises(ValueError):
                imp.import_data(source, dest)
        self.assertFalse(dest.exists())
        self.assertEqual(list(dest.parent.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
