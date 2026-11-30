#!/usr/bin/env python3
"""Original-free bounded V1403 host-observation privacy and scope tests."""
import inspect
from pathlib import Path
import unittest

from windows_startup_scope_v434 import MAX_LOG
from windows_original_runtime_reason_v1403 import observe


class OriginalWindowsHostObservations(unittest.TestCase):
    def test_fixed_source_defined_categories_only(self):
        for raw,unknown,null in (
            (b'',0,0),
            (b'UNKNOWN DISPATCH TO 0x80004000\n',1,0),
            (b'[run_game] PC=0 (branch to NULL), last PCs: 0x80004000\n',0,1),
            (b'UNKNOWN DISPATCH TO 0x80004000\n[run_game] PC=0 (branch to NULL)\n',1,1),
            (b'prefix UNKNOWN DISPATCH TO 0x80004000\n',0,0),
        ):
            with self.subTest(raw=raw[:12]):
                for rc in (0,1,126):
                    line=observe(raw,rc)
                    self.assertEqual(line,
                        f'V1403_WINDOWS_HOST_OBSERVATIONS unknown_dispatch_seen={unknown} '
                        f'null_pc_seen={null} exit_126_seen={int(rc==126)} boot_verified=0')
                    self.assertNotIn('0x',line)
                    self.assertNotIn('80004000',line)

    def test_host_lifecycle_uses_only_public_runtime_milestone_presence(self):
        from windows_original_runtime_reason_v1403 import lifecycle
        cases=(
            (b'',(0,0,0,0)),
            (b'[Loader] Loading section at 0x80004000 size 0x10\n',(1,0,0,0)),
            (b'[Thread] CPU Core started. pc=0x80004000 is_running=1\n',(0,1,0,0)),
            (b'[Thread] CPU Core exited: shutdown requested (window closed or quit). NOT a crash.\n',(0,0,1,0)),
            (b'[Thread] CPU Core CRASHED (jumped to 0). Final PC: 0x80004000, LR: 0x80004004\n',(0,0,0,1)),
            (b'prefix [Thread] CPU Core started. pc=0x80004000\n',(0,0,0,0)),
        )
        for raw,flags in cases:
            with self.subTest(raw=raw[:24]):
                for rc in (0,1,126):
                    line=lifecycle(raw,rc)
                    self.assertEqual(line,
                        'V1403_WINDOWS_HOST_LIFECYCLE '
                        f'section_seen={flags[0]} cpu_started={flags[1]} '
                        f'cpu_exited={flags[2]} cpu_crashed={flags[3]} boot_verified=0')
                    self.assertNotIn('0x',line)
                    self.assertNotIn('80004000',line)

    def test_lifecycle_rejects_bad_inputs(self):
        from windows_original_runtime_reason_v1403 import lifecycle
        for raw in ('text',None,bytearray(b'x'),b'x'*(MAX_LOG+1)):
            with self.subTest(raw_type=str(type(raw))),self.assertRaises(ValueError):
                lifecycle(raw,1)
        for rc in (True,False,'1',None):
            with self.subTest(rc=rc),self.assertRaises(ValueError):
                lifecycle(b'',rc)

    def test_refuses_unbounded_or_nonbytes(self):
        for raw in ('text',None,bytearray(b'abc'),b'x'*(MAX_LOG+1)):
            with self.subTest(type=str(type(raw))),self.assertRaises(ValueError):
                observe(raw,1)

    def test_observations_do_not_override_original_time_audit(self):
        with self.assertRaises(ValueError):
            observe(b'',True)
        from windows_full_build_v426 import build
        src=inspect.getsource(build)
        self.assertIn("from windows_original_runtime_reason_v1403 import observe",src)
        self.assertIn("print(original_host_observe(raw,rc),flush=True)",src)
        self.assertIn("from windows_original_runtime_reason_v1403 import lifecycle as original_host_lifecycle",src)
        self.assertIn("print(original_host_lifecycle(raw,rc),flush=True)",src)
        self.assertIn("row,ok=inspect_success_time(raw,rc",src)
        self.assertLess(src.index("row,ok=inspect_success_time(raw,rc"),
                        src.index("from windows_original_runtime_reason_v1403 import observe"))
        workflow=(Path(__file__).resolve().parents[2]/
                  '.github/workflows/wii-v1403-windows-time-owner.yml').read_text(encoding='utf-8')
        self.assertIn('test_windows_original_runtime_reason_v1403.py',workflow)
        self.assertNotIn('upload-artifact',workflow)


if __name__=='__main__':
    unittest.main()
