#!/usr/bin/env python3
"""Verify the same real C++ restore and handler witnesses in both tick policies.

No DOL, ELF, translated output or owner data is read. Every instruction-count
step is synthetic and deliberately explicit so host dispatch cannot hide a gap.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "test_v919_combined_restore_handoff.cpp"
MARKER = "V919_COMBINED_RESTORE synthetic=1 valid=1 refused=8 original_execution=0"


class V919RestoreGprPolicy(unittest.TestCase):
    def test_guest_only_and_legacy_restore_handoff(self):
        compiler = shutil.which("g++")
        if compiler is None:
            self.skipTest("C++20 compiler unavailable")
        with tempfile.TemporaryDirectory() as work:
            for policy in (0, 1):
                with self.subTest(policy=policy):
                    exe = Path(work) / f"v919-restore-{policy}"
                    build = subprocess.run(
                        [compiler, "-std=c++20", "-O1", "-g", "-Wall", "-Wextra",
                         "-Werror", "-fsanitize=address,undefined", "-fno-pie",
                         "-no-pie", "-fno-omit-frame-pointer", "-I", str(HERE),
                         f"-DUNDERCOVER_WII_GUEST_ONLY_DISPATCH={policy}",
                         str(SOURCE), "-o", str(exe)],
                        capture_output=True, text=True, timeout=60)
                    self.assertEqual(build.returncode, 0,
                                     build.stdout + build.stderr)
                    result = subprocess.run([str(exe)], capture_output=True,
                                            text=True, timeout=15)
                    self.assertEqual(result.returncode, 0,
                                     result.stdout + result.stderr)
                    self.assertEqual(result.stdout.strip(), MARKER)
                    self.assertNotIn("runtime error:", result.stderr)

    def test_no_original_game_inputs_or_host_tick_fabrication(self):
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("SiHandlerReturnWitness handler(", source)
        self.assertIn("GprRestoreWitness restore(", source)
        self.assertIn("handler.restore_returned(", source)
        self.assertIn("handler.callback_returned(", source)
        self.assertIn("UNDERCOVER_WII_GUEST_ONLY_DISPATCH", source)
        for forbidden in ("NfsMWRelease", "originals/", "micro_interpret(",
                          "host_dispatch_tick", "ctx.inst_count++"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
