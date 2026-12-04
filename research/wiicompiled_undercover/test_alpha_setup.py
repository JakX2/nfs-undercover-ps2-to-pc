import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import alpha_setup as a


class AlphaSetupTests(unittest.TestCase):
    def test_art_validation(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(a, "ART", {"test.rgba": (3, hashlib.sha256(b"abc").hexdigest())}):
                with self.assertRaises(ValueError):
                    a.check_art(root)
                (root / "test.rgba").write_bytes(b"abc")
                a.check_art(root)
                (root / "test.rgba").write_bytes(b"abd")
                with self.assertRaises(ValueError):
                    a.check_art(root)

    def test_bundled_artwork(self):
        archive = Path(a.__file__).parent / "artwork" / a.ART_BUNDLE
        artwork = a.read_art_bundle(archive)
        self.assertEqual(set(artwork), set(a.ART))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a.check_art_destinations(root, artwork)
            self.assertEqual(list(root.iterdir()), [])
            first = root / next(iter(artwork))
            first.write_bytes(artwork[first.name])
            before = first.stat().st_mtime_ns
            a.install_art(root, artwork)
            a.check_art(root)
            a.install_art(root, artwork)
            self.assertEqual(first.stat().st_mtime_ns, before)
            first.write_bytes(b"different")
            with self.assertRaises(ValueError):
                a.install_art(root, artwork)
            self.assertEqual(first.read_bytes(), b"different")

    def test_corrupt_bundle(self):
        archive = Path(a.__file__).parent / "artwork" / a.ART_BUNDLE
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / a.ART_BUNDLE
            data = archive.read_bytes()
            path.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            with self.assertRaises(ValueError):
                a.read_art_bundle(path)

    def test_fresh_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a.check_fresh(root)
            for name in a.OUTPUTS:
                path = root / name
                path.write_bytes(b"existing")
                with self.assertRaises(ValueError):
                    a.check_fresh(root)
                self.assertEqual(path.read_bytes(), b"existing")
                path.unlink()

    def test_command_graph(self):
        root = Path("C:/alpha")
        tools = root / "port/research/wiicompiled_undercover"
        plan = dict(a.commands(root, tools, "python", 6))
        self.assertEqual(list(plan), ["clone", "checkout", "translate", "audio", "configure", "build", "linkcheck"])
        self.assertIn(a.PIN, plan["checkout"])
        self.assertIn("--no-comments", plan["translate"])
        self.assertIn("-DUC_AEMS_NATIVE_DIR=" + (root / "aems-native").as_posix(), plan["configure"])
        self.assertIn("-DUC_AEMS_CAPTURE=OFF", plan["configure"])
        self.assertIn("-DUC_PC_TEX_CAPTURE=OFF", plan["configure"])
        self.assertTrue(all("-D" + name + "=ON" in plan["configure"] for name in a.OPTIONS))
        self.assertEqual(plan["build"][-3:], ["wiiboot", "--parallel", "6"])

    def test_link_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            work = root / "build-work"
            generated = work / "generated"
            generated.mkdir(parents=True)
            build = root / "build-integrated"
            build.mkdir()
            (generated / "report.txt").write_text("entries 12 (1 inside units)\n")
            (generated / "symbols.tsv").write_text("synthetic\n")
            (build / "wiiboot.exe").write_bytes(b"synthetic")
            log = work / "linkcheck.private.log"
            log.write_text("linked 11 recompiled functions; first 80000000, last 80000040\n")
            with self.assertRaises(ValueError):
                a.verify_link(root)
            log.write_text("linked 12 recompiled functions; first 80000000, last 80000040\n")
            a.verify_link(root)
            (build / "wiiboot.exe").unlink()
            with self.assertRaises(ValueError):
                a.verify_link(root)

    def test_failed_stage_and_exclusive_log(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "build-work").mkdir()
            import os
            with self.assertRaises(subprocess.CalledProcessError):
                a.run_stage("fake", [sys.executable, "-c", "print('failed'); raise SystemExit(2)"], root, os.environ.copy())
            log = root / "build-work/fake.private.log"
            self.assertIn("failed", log.read_text())
            with self.assertRaises(FileExistsError):
                a.run_stage("fake", [sys.executable, "-c", "print('overwrite')"], root, os.environ.copy())
            self.assertNotIn("overwrite", log.read_text())

    def test_launch_command(self):
        cmd = a.launcher_text()
        self.assertIn(r'-Root "%~dp0."', cmd)
        self.assertIn(r'-RuntimeBin "%~dp0build-integrated"', cmd)
        self.assertNotIn("msys64", cmd.lower())

    def test_recursive_runtime_plan(self):
        from portable_runtime import plan_dlls
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            runtime = root / "runtime"
            system = root / "system"
            build = root / "build"
            for directory in (runtime, system, build):
                directory.mkdir()
            exe = build / "wiiboot.exe"
            exe.write_bytes(b"exe")
            (runtime / "sdl3.dll").write_bytes(b"sdl")
            (runtime / "libc++.dll").write_bytes(b"c++")
            (system / "kernel32.dll").write_bytes(b"system")
            graph = {"wiiboot.exe": {"SDL3.dll", "KERNEL32.dll"},
                     "sdl3.dll": {"libc++.dll", "api-ms-win-core-test.dll"},
                     "libc++.dll": {"SDL3.dll"}}
            plan = plan_dlls(exe, runtime, system, lambda p: graph[p.name])
            self.assertEqual(set(plan), {"sdl3.dll", "libc++.dll"})
            (build / "sdl3.dll").write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                plan_dlls(exe, runtime, system, lambda p: graph[p.name])
            (build / "sdl3.dll").unlink()
            (runtime / "libc++.dll").unlink()
            with self.assertRaises(ValueError):
                plan_dlls(exe, runtime, system, lambda p: graph[p.name])


if __name__ == "__main__":
    unittest.main()
