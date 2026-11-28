#!/usr/bin/env python3
"""Original-free V950 callback dispatch guest clock test, both build policies."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent

class DispatchClock(unittest.TestCase):
    def test_guest_and_legacy_dispatch_without_host_tick_forgery(self):
        compiler=shutil.which("g++")
        if not compiler:self.skipTest("C++20 GCC unavailable")
        with tempfile.TemporaryDirectory() as td:
            for policy in (0,1):
                with self.subTest(guest_only=policy):
                    exe=Path(td)/("second-ack-"+str(policy))
                    cmd=[compiler,"-std=c++20","-O1","-g","-Wall","-Wextra","-Werror",
                         "-fsanitize=address,undefined","-fno-pie","-no-pie",
                         "-fno-omit-frame-pointer","-I",str(HERE),
                         f"-DUNDERCOVER_WII_GUEST_ONLY_DISPATCH={policy}",
                         str(HERE/"test_second_completion_ack_v950.cpp"),"-o",str(exe)]
                    built=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
                    self.assertEqual(built.returncode,0,built.stdout+built.stderr)
                    done=subprocess.run([str(exe)],capture_output=True,text=True,timeout=15)
                    self.assertEqual(done.returncode,0,done.stdout+done.stderr)
                    self.assertIn(f"V950_DISPATCH_CLOCK synthetic=1 valid=1 refused=1 guest_only={policy}",done.stdout)
                    self.assertIn("V950_SECOND_ACK synthetic=1 valid=8 refused=28",done.stdout)
                    self.assertNotIn("runtime error:",done.stderr)

    def test_unknown_policy_is_refused_at_compile_time(self):
        compiler=shutil.which("g++")
        if not compiler:self.skipTest("C++20 GCC unavailable")
        bad=subprocess.run([compiler,"-std=c++20","-fsyntax-only","-I",str(HERE),
                            "-DUNDERCOVER_WII_GUEST_ONLY_DISPATCH=2",
                            str(HERE/"test_second_completion_ack_v950.cpp")],
                           capture_output=True,text=True,timeout=60)
        self.assertNotEqual(bad.returncode,0)
        self.assertIn("unknown native dispatch guest tick policy",bad.stderr)
if __name__=="__main__":unittest.main()
