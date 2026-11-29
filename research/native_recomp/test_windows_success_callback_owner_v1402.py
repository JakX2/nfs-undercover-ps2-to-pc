#!/usr/bin/env python3
"""Default-off Windows V1402 callback original owner gate/source checks."""
import inspect
import unittest
from pathlib import Path

from windows_full_build_v426 import build,BuildError
import windows_success_callback_full_build_v1402 as owner
import windows_success_callback_v1402 as audit

HERE=Path(__file__).resolve().parent


class WindowsCallbackOwner(unittest.TestCase):
    def test_scoped_windows_mode_preserves_v1401_and_earlier_lanes(self):
        src=inspect.getsource(build)
        for marker in ('owner_native_success_callback=False','success_callback_scope',
                       "run_stage('success_callback_observer',",
                       'prepare_windows_success_callback_v1402.py',
                       "run_stage('success_alarm_observer',",
                       "run_stage('success_third_observer',",
                       "env['UNDERCOVER_V1095_AFTER_ALARM']='1'",
                       'row,ok=inspect_success_callback(raw,rc',
                       'windows_success_callback_v1402 import diagnostic as handler_time_diagnostic'):
            with self.subTest(required=marker):
                self.assertIn(marker,src)
        self.assertFalse(audit.inspect(b'',0)[1])

    def test_owner_wrapper_requires_all_prior_original_evidence(self):
        source=inspect.getsource(owner.main)
        for field in ('owner_native_success_callback=True',
                      'owner_native_success_alarm=True',
                      'owner_native_success_third=True',
                      'owner_native_transfer_abi=True',
                      'owner_native_success_frontier=True',
                      'owner_native_shared_post_ack=True',
                      "scope='os-si-handler-time'"):
            with self.subTest(required=field):
                self.assertIn(field,source)
        self.assertNotIn('--successful-response',source)
        for name in ('wii-v1400-windows-success-third.yml',
                     'wii-v1401-windows-alarm-owner.yml',
                     'wii-windows-success-abi.yml'):
            flow=(HERE.parent.parent/'.github/workflows'/name).read_text(encoding='utf-8')
            self.assertNotIn('windows_success_callback_full_build_v1402.py',flow)

    def test_explicit_private_gate_and_unconditional_cleanup(self):
        flow=(HERE.parent.parent/'.github/workflows/wii-v1402-windows-callback-owner.yml').read_text(encoding='utf-8')
        for field in ('needs: source-gates',
                      "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
                      "contains(github.event.head_commit.message, '[v1402-owner-run]')",
                      'cancel-in-progress: false',
                      'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
                      '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                      'windows_success_callback_full_build_v1402.py',
                      'Remove original inputs and generated code',
                      'if: always()','test_windows_success_callback_v1402.py',
                      'test_windows_success_callback_build_v1402.py',
                      'test_windows_success_callback_owner_v1402.py'):
            self.assertIn(field,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)


if __name__=='__main__':
    unittest.main()
