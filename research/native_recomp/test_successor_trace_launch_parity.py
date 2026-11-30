#!/usr/bin/env python3
"""Original-free gated owner-run diagnostic mode parity for later Wii startup.

No proprietary input, translation or native owner job is requested by this
test. It checks all future stages in one place to prevent a six-stage
sequence of silent runtime flag mismatches.
"""
from pathlib import Path
from unittest.mock import patch
import unittest

import windows_full_build_v426 as driver
from windows_full_build_v426 import native_call_trace_launch_flag

ROOT=Path(__file__).resolve().parents[2]
CASES=(
    (1430,'wii-v1430-windows-handler-owner.yml',
     'windows_success_handler_full_build_v1430.py'),
    (1440,'wii-v1440-windows-rfi-owner.yml',
     'windows_success_rfi_full_build_v1440.py'),
    (1450,'wii-v1450-windows-dispatch-owner.yml',
     'windows_success_dispatch_full_build_v1450.py'),
    (1460,'wii-v1460-windows-ack-owner.yml',
     'windows_success_ack_full_build_v1460.py'),
    (1461,'wii-v1461-windows-ack-helper-owner.yml',
     'windows_success_ack_helper_full_build_v1461.py'),
    (1462,'wii-v1462-windows-ack-callback-owner.yml',
     'windows_success_ack_callback_full_build_v1462.py'),
)


class LaterOriginalRuntimeParity(unittest.TestCase):
    def test_owner_routes_use_tagged_only_verified_legacy_runtime_mode(self):
        for version,file,entry in CASES:
            with self.subTest(version=version):
                path=ROOT/'.github/workflows'/file
                flow=path.read_text(encoding='utf-8')
                expr=(
                    "UNDERCOVER_NATIVE_TRACE_SUMMARY: ${{ github.event_name == 'push' "
                    f"&& contains(github.event.head_commit.message, '[v{version}-owner-run]') "
                    "&& '1' || '0' }}"
                )
                self.assertEqual(flow.count(expr),1)
                self.assertEqual(flow.count("name: Translate link execute and audit original Windows"),1)
                self.assertLess(flow.index('needs: source-gates'),flow.index(expr))
                self.assertLess(flow.index('Authenticate private DOL and ELF'),flow.index(expr))
                self.assertLess(flow.index(expr),flow.index(entry+' (Join-Path'))
                self.assertIn('if: github.ref == \'refs/heads/research/wii-native-recomp-preflight\'',flow)
                self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",flow)
                self.assertIn('cancel-in-progress: false',flow)
                self.assertIn("'test_successor_trace_launch_parity.py')) {",flow)
                self.assertIn("'research/native_recomp/test_successor_trace_launch_parity.py'",flow)
                self.assertNotIn('UNDERCOVER_NATIVE_TRACE_CAPTURE:',flow)
                self.assertNotIn('upload-artifact',flow)
                self.assertNotIn('download-artifact',flow)

    def test_unchanged_shared_debug_flag_is_no_game_execution_and_default_off(self):
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'1'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'1')
            self.assertEqual(native_call_trace_launch_flag(False,True),'0')
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'0'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'0')
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
        with patch.dict(driver.os.environ,{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'false'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'0')

    def test_private_build_still_sanitizes_only_canonical_trace_lines(self):
        import inspect
        from trace_calls import audit_view
        from test_windows_success_suffix_v1422 import PREFIX,SUFFIX,SUCCESS
        from windows_success_suffix_v1422 import inspect as verify
        src=inspect.getsource(driver.build)
        self.assertIn("if not synthetic and env.get('NWII_TRACE_CALLS')=='1':",src)
        self.assertIn('raw=audit_view(raw)',src)
        self.assertIn('row,ok=inspect_success_ack_callback(raw,rc',src)
        self.assertIn('row,ok=inspect_success_handler_return(raw,rc',src)
        self.assertTrue(verify(audit_view(SUCCESS),0)[1])
        canonical=(
            b'[CALL] 0x8000403C lr=0x8000401C '
            b'r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 '
            b'r13=0x0 r1=0x80000000\n'
        )
        self.assertFalse(verify(PREFIX+canonical+SUFFIX+b'\n',0)[1])
        self.assertTrue(verify(audit_view(PREFIX+canonical+SUFFIX+b'\n'),0)[1])
        for bad in (SUCCESS+canonical,SUCCESS+b'[CALL] INVALID\n',
                    SUCCESS+b'UNRECOGNIZED\n'):
            with self.subTest(bad=bad[-45:]):
                self.assertFalse(verify(audit_view(bad),0)[1])


if __name__=='__main__':
    unittest.main()
