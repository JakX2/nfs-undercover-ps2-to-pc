#!/usr/bin/env python3
"""Original-free deterministic tests for identical-binary trace-flag trials."""
import unittest
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from same_image_flag_compare import compare, public_summary


def input_files(root):
    exe = root / "synthetic.exe"
    dol = root / "synthetic.dol"
    config = root / "settings.toml"
    exe.write_bytes(b"synthetic PE marker")
    dol.write_bytes(b"synthetic input")
    config.write_text('[system]\nplatform = "Wii"\n', encoding="utf-8")
    return exe, dol, config


def env():
    return {
        "NWII_TRACE": "1",
        "NWII_TRACE_CALLS": "0",
        "UNDERCOVER_V1103_POSTALARM_TIME": "1",
        "UNDERCOVER_V1111_POSTALARM_FRONTIER": "1",
        "EXTRA": "unchanged",
    }


def private_report(out, mode):
    (out / "native_trace.private.txt").write_text(
        "PRIVATE OWNER TRACE. Never publish or upload.\n"
        "stop=explicit_nonzero code=126 entries=" + ("3" if mode == "0" else "4") +
        " leaves=2 hle=1 resumes=0 coalesced=0 unknown=0 last=leave depth=0\n"
        "tail seq=0 kind=1 addr=0x80004000 pc=0x80004000 lr=0x80004000\n",
        encoding="utf-8")


class SameImageFlags(unittest.TestCase):
    def test_exact_one_exe_dol_config_timeout_and_flag_delta(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            base = env()
            seen = []
            def fake_run(args, log, timeout, *, env, cwd, timeout_status):
                seen.append((args, log, timeout, env.copy(), cwd))
                self.assertEqual(args[:2], [exe, dol])
                self.assertEqual(args[2].read_bytes(), config.read_bytes())
                self.assertEqual(env["NWII_TRACE_OUT"], str(cwd))
                self.assertEqual(env["NWII_TRACE"], "1")
                log.write_bytes(b"private original-free fixture\n")
                private_report(cwd, env["NWII_TRACE_CALLS"])
                timeout_status["expired"] = False
                return 126
            pair = compare(exe, dol, config, root / "private-work", base,
                           runner=fake_run, deadline_seconds=20)
            self.assertEqual(base, env())
            self.assertEqual(len(seen), 2)
            self.assertEqual([x[3]["NWII_TRACE_CALLS"] for x in seen], ["0", "1"])
            self.assertEqual(seen[0][0][:2], seen[1][0][:2])
            self.assertEqual([x[2] for x in seen], [20, 20])
            self.assertEqual(seen[0][0][2].read_bytes(),
                             seen[1][0][2].read_bytes())
            for key in ("UNDERCOVER_V1103_POSTALARM_TIME",
                        "UNDERCOVER_V1111_POSTALARM_FRONTIER", "EXTRA"):
                self.assertEqual(seen[0][3][key], seen[1][3][key])
            changed = {key for key in seen[0][3] if
                       seen[0][3][key] != seen[1][3][key]}
            self.assertEqual(changed,
                             {"NWII_TRACE_CALLS", "NWII_TRACE_OUT", "HOME", "USERPROFILE"})
            pub = public_summary(pair)
            self.assertEqual(len(pub), 3)
            self.assertIn("trace_present=1", pub[0])
            self.assertIn("calls=0 exit=nonzero", pub[1])
            self.assertIn("calls=1 exit=nonzero", pub[2])
            self.assertIn("entries=3", pub[1])
            self.assertIn("entries=4", pub[2])
            for text in pub:
                self.assertNotIn("0x8000", text)
                self.assertNotIn(str(exe), text)
                self.assertNotIn("synthetic.dol", text)

    def test_missing_trace_remains_inconclusive(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            def fake_run(args, log, seconds, *, env, cwd, timeout_status):
                log.write_bytes(b"")
                timeout_status["expired"] = False
                if env["NWII_TRACE_CALLS"] == "1":
                    private_report(cwd, "1")
                return 0
            pair = compare(exe, dol, config, root / "private-work", env(),
                           runner=fake_run)
            self.assertIn("trace_present=0", public_summary(pair)[0])
            self.assertIn("status=absent", public_summary(pair)[1])
            self.assertIn("status=ok", public_summary(pair)[2])

    def test_rejects_mutated_executable_before_second_run(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            calls = []
            def fake_run(args, log, seconds, *, env, cwd, timeout_status):
                calls.append(env["NWII_TRACE_CALLS"])
                exe.write_bytes(b"changed")
                log.write_bytes(b"")
                timeout_status["expired"] = False
                return 126
            with self.assertRaisesRegex(ValueError, "private_input_modified"):
                compare(exe, dol, config, root / "private-work", env(),
                        runner=fake_run)
            self.assertEqual(calls, ["0"])

    def test_existing_scratch_and_invalid_base_environment_refused(self):
        for changed in (
            {"NWII_TRACE": "0"},
            {"NWII_TRACE_CALLS": "neither"},
            {"NWII_TRACE_ONLY": "0x0"},
            {"UNDERCOVER_V1103_POSTALARM_TIME": 1},
        ):
            with self.subTest(changed=changed), TemporaryDirectory() as td:
                root = Path(td)
                exe, dol, config = input_files(root)
                flags = env()
                flags.update(changed)
                with self.assertRaisesRegex(ValueError, "private_trace_environment"):
                    compare(exe, dol, config, root / "private-work", flags,
                            runner=lambda *args, **kwargs: self.fail("unexpected launch"))
                self.assertFalse((root / "private-work").exists())
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            (root / "private-work").mkdir()
            with self.assertRaisesRegex(ValueError, "private_scratch_exists"):
                compare(exe, dol, config, root / "private-work", env())

    def test_rejects_worktree_and_input_alias_before_launch(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            (root / ".git").mkdir()
            with self.assertRaisesRegex(ValueError, "private_scratch_inside_git"):
                compare(exe, dol, config, root / "private-work", env())
            self.assertFalse((root / "private-work").exists())
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            with self.assertRaisesRegex(ValueError, "private_input_alias"):
                compare(exe, exe, config, root / "private-work", env())

    def test_timeout_and_unbounded_logs_cannot_look_conclusive(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            exe, dol, config = input_files(root)
            def fake_run(args, log, seconds, *, env, cwd, timeout_status):
                log.write_bytes(b"")
                timeout_status["expired"] = env["NWII_TRACE_CALLS"] == "0"
                private_report(cwd, env["NWII_TRACE_CALLS"])
                return 124
            pair = compare(exe, dol, config, root / "private-work", env(),
                           runner=fake_run)
            self.assertEqual((pair[0].exit_class, pair[1].exit_class),
                             ("timeout", "nonzero"))
            self.assertIn("trace_present=0", public_summary(pair)[0])


    def test_real_native_cpp_probe_one_binary_two_launches(self):
        # This is a new, non-game executable. It checks the real process
        # environment and the same bounded C++ reporter as private builds.
        with TemporaryDirectory() as td:
            root = Path(td)
            src = root / "probe.cpp"
            src.write_text(
                '#include "call_trace.h"\\n'
                '#include <cstdlib>\\n'
                '#include <cstring>\\n'
                'struct CPU { unsigned pc=0x80004000u, lr=0x80004004u; };\\n'
                'int main(int argc, char **argv) {\\n'
                '  if (argc != 3) return 82;\\n'
                '  CPU ctx;\\n'
                '  NWII_TRACE_SCOPE(0x80004000u,ctx,0);\\n'
                '  const char *f=std::getenv("NWII_TRACE_CALLS");\\n'
                '  if (!f || (std::strcmp(f,"0") && std::strcmp(f,"1"))) return 83;\\n'
                '  NWII_TRACE_EXIT(std::strcmp(f,"1")==0 ? 31 : 30);\\n'
                '}\\n', encoding="utf-8")
            includes = (Path(__file__).resolve().parents[1] / "hle_bootstrap").as_posix()
            (root / "CMakeLists.txt").write_text(
                'cmake_minimum_required(VERSION 3.20)\\n'
                'project(NativeTwoLaunchProbe LANGUAGES CXX)\\n'
                'set(CMAKE_CXX_STANDARD 20)\\n'
                'add_executable(probe "probe.cpp")\\n'
                f'target_include_directories(probe PRIVATE "{includes}")\\n'
                'target_compile_definitions(probe PRIVATE NWII_CALL_TRACE=1)\\n',
                encoding="utf-8")
            cfg = ["cmake", "-S", str(root), "-B", str(root / "build")]
            if os.name == "nt":
                cfg += ["-G", "Visual Studio 17 2022", "-A", "x64"]
            result = subprocess.run(cfg, capture_output=True, timeout=90)
            self.assertEqual(result.returncode, 0,
                             (result.stdout + result.stderr)[-2000:])
            result = subprocess.run(
                ["cmake", "--build", str(root / "build"),
                 "--config", "Release", "--parallel", "2"],
                capture_output=True, timeout=180)
            self.assertEqual(result.returncode, 0,
                             (result.stdout + result.stderr)[-2000:])
            exe = root / "build" / ("Release/probe.exe" if os.name == "nt" else "probe")
            dol = root / "synthetic.dol"
            config = root / "settings.toml"
            dol.write_bytes(b"synthetic-dol-no-game")
            config.write_text('[system]\\nplatform = "Wii"\\n', encoding="utf-8")
            pair = compare(exe, dol, config, root / "private-work", env())
            self.assertEqual([x.exit_class for x in pair], ["nonzero", "nonzero"])
            summaries = public_summary(pair)
            self.assertIn("trace_present=1", summaries[0])
            self.assertIn("calls=0 exit=nonzero", summaries[1])
            self.assertIn("calls=1 exit=nonzero", summaries[2])
            self.assertIn("entries=1", summaries[1])
            self.assertIn("entries=1", summaries[2])
            self.assertIn("last=enter depth=1", summaries[1])
            self.assertIn("last=enter depth=1", summaries[2])
            self.assertNotEqual(
                (root / "private-work/calls_0/native_trace.private.txt").read_bytes(),
                b"")
            self.assertNotEqual(
                (root / "private-work/calls_1/native_trace.private.txt").read_bytes(),
                b"")



if __name__ == "__main__":
    unittest.main()
