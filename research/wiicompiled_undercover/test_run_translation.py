"""Synthetic-only tests for the generic WiiCompiled adapter."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "native_recomp"))
from test_wii_recomp_preflight import make_pair
from run_translation import prepare, write_map, metadata_counts, run_stage


class GenericProfileTests(unittest.TestCase):
    def test_map_is_bare_hex_and_preserves_thunks(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "map.txt"
            addresses = write_map([(0x80000000, 4, "ordinary", 1),
                                   (0x80000000, 4, "_save_gpr_14", 0),
                                   (0x80000004, 4, "_save_gpr_15", 1),
                                   (0x80000008, 4, "weird symbol()", 1)], p)
            self.assertEqual(len(addresses), 3)
            self.assertEqual(p.read_text().splitlines(),
                             ["80000000 _save_gpr_14", "80000004 _save_gpr_15",
                              "80000008 func_80000008"])

    def test_generic_profile_disables_foreign_address_hooks(self):
        with tempfile.TemporaryDirectory() as d:
            elf, dol = make_pair()
            summary, addresses, manifest = prepare(elf, dol, Path(d))
            self.assertEqual(len(addresses), 2)
            self.assertEqual(summary["dol_nonpadding_bytes_verified"], 32)
            self.assertTrue((Path(d) / "empty-native/src").is_dir())
            text = manifest.read_text()
            self.assertIn("native_registration_root: empty-native/src", text)
            self.assertIn("native_abi_directories: []", text)
            self.assertIn("allow_unsupported_instructions: false", text)
            self.assertIn("80004000 __init_registers", (Path(d) / "private_function_map.txt").read_text())

    def test_metadata_distinguishes_skipped_mapped_entries(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "metadata.json"
            data = {"format": "mkw-base-translation-output", "formatVersion": 2,
                    "quality": {"unsupportedInstructionCount": 0, "invalidSsaFunctionCount": 0},
                    "functions": [{"entryPoint": 1}, {"entryPoint": 3}]}
            p.write_text(json.dumps(data))
            self.assertEqual(metadata_counts(p, {1, 2}),
                             dict(translated=2, mapped=1, missing=1, unsupported=0, invalid_ssa=0))
            data["functions"].append({"entryPoint": 1})
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                metadata_counts(p, {1, 2})

    def test_stage_keeps_child_output_private_and_fails_nonzero(self):
        import contextlib
        import io
        import os
        with tempfile.TemporaryDirectory() as d:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                ok = run_stage("test", [sys.executable, "-c", "print('private sentinel'); raise SystemExit(7)"],
                               Path(d), os.environ.copy(), 10)
            self.assertFalse(ok)
            self.assertIn("rc=7", output.getvalue())
            self.assertNotIn("private sentinel", output.getvalue())
            self.assertIn("private sentinel", (Path(d) / "test.private.log").read_text())


if __name__ == "__main__":
    unittest.main()
