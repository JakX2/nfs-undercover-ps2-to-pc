#!/usr/bin/env python3
"""No-original trace controls and owner-private summary tests."""
import inspect
from pathlib import Path
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'native_recomp'))
from windows_full_build_v426 import build,native_scope_trace_public


class OwnerTraceContract(unittest.TestCase):
    def test_trace_capture_off_unless_explicit_opt_in(self):
        src=inspect.getsource(build)
        for marker in (
            "os.environ.get('UNDERCOVER_NATIVE_TRACE_CAPTURE')=='1'",
            "not synthetic and",
            "run_stage('native_trace_emitter'",
            "'hle_bootstrap/apply_call_trace.py'",
            "run_stage('native_trace_exits'",
            "'--require-owner-observer'",
            "'hle_bootstrap/apply_generated_exit_trace.py'",
            "' /DNWII_CALL_TRACE=1' if trace_capture else ''",
            "NWII_TRACE_CALLS=native_call_trace_launch_flag(synthetic,trace_capture)",
            "env.update(NWII_TRACE='1',NWII_TRACE_OUT=str(launch))",
            "print(native_scope_trace_public(launch),flush=True)",
            "if not synthetic and native_call_trace_enabled() and not trace_capture:",
        ):
            with self.subTest(marker=marker):self.assertIn(marker,src)
        self.assertLess(src.index("run_stage('native_trace_emitter'"),
                        src.index("run_stage('translator_config'"))
        self.assertLess(src.index("run_stage('native_trace_exits'"),
                        src.index("run_stage('native_config'"))
        self.assertLess(src.index("run_stage('native_trace_exits'"),
                        src.index("rc=command([exe,dol,config]"))

    def test_public_summary_never_prints_original_addresses_or_names(self):
        with tempfile.TemporaryDirectory() as td:
            launch=Path(td)
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=absent boot_verified=0')
            private=launch/'native_trace.private.txt'
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=0 entries=12 leaves=11 hle=1 resumes=9 coalesced=5000 unknown=2 last=leave depth=0\n'
                'head seq=0 kind=1 addr=0x80004000 pc=0x80004000 lr=0x80004500 name=OSInit\n',
                encoding='utf-8')
            line=native_scope_trace_public(launch)
            self.assertEqual(line,
                'NATIVE_SCOPE_TRACE status=ok entries=12 leaves=11 hle=1 '
                'resumes=9 coalesced=5000 unknown=2 stop=explicit_zero last=leave depth=0 boot_verified=0')
            self.assertNotIn('0x8000',line)
            self.assertNotIn('OSInit',line)
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=normal_process_exit code=-1 entries=12 leaves=11 hle=1 resumes=9 coalesced=5000 unknown=2 last=leave depth=0\n'
                'head seq=0 kind=1 addr=0x80004000 pc=0x80004000 lr=0x80004500 name=OSInit\n',
                encoding='utf-8')
            normal=native_scope_trace_public(launch)
            self.assertEqual(normal,
                'NATIVE_SCOPE_TRACE status=ok entries=12 leaves=11 hle=1 '
                'resumes=9 coalesced=5000 unknown=2 stop=normal_process_exit last=leave depth=0 boot_verified=0')
            self.assertNotIn('0x8000',normal)
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=1 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=0\n',
                encoding='utf-8')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=0 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 last=0x80001234 depth=0\n',
                encoding='utf-8')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=0 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=33\n'
                'frame0=0x80001234\n',encoding='utf-8')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_text('guest PC 0x80001234\n')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_bytes(b'PRIVATE OWNER TRACE. Never publish or upload.\n'
                                +b'stop=explicit_zero code=0 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 ')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')

    def test_trace_is_not_a_boot_verifier(self):
        src=inspect.getsource(build)
        self.assertIn('if owner_native_success_time:',src)
        self.assertNotIn("if trace_capture:\n        ok=True",src)


if __name__=='__main__':
    unittest.main()
