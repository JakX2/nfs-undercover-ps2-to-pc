#!/usr/bin/env python3
"""Default-off V1401 original Windows alarm build and workflow contracts."""
import inspect
import unittest
from pathlib import Path

from windows_full_build_v426 import build,BuildError
import windows_success_alarm_full_build_v1401 as owner
import windows_success_alarm_v1401 as audit
from audit_v1054_third_alarm import RESULT as ALARM

HERE=Path(__file__).resolve().parent


class WindowsSuccessAlarmOwner(unittest.TestCase):
    def test_owner_scope_and_separate_staging(self):
        src=inspect.getsource(build)
        for marker in ('owner_native_success_alarm=False','success_alarm_scope',
                       "run_stage('success_alarm_observer',",
                       'prepare_windows_success_alarm_v1401.py',
                       "run_stage('success_third_observer',",
                       'UNDERCOVER_V1048_THIRD_ALARM',
                       'row,ok=inspect_success_alarm(raw,rc',
                       'windows_success_alarm_v1401 import diagnostic as handler_time_diagnostic'):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)
        self.assertFalse(audit.inspect(ALARM+b'\n',0)[1])

    def test_owner_wrapper_requires_every_original_gate(self):
        s=inspect.getsource(owner.main)
        for marker in ('owner_native_success_alarm=True','owner_native_success_third=True',
                       'owner_native_transfer_abi=True','owner_native_success_frontier=True',
                       'owner_native_shared_post_ack=True',"scope='os-si-handler-time'"):
            with self.subTest(marker=marker):
                self.assertIn(marker,s)
        self.assertNotIn('--successful-response',s)
        for name in ('wii-v1400-windows-success-third.yml',
                     'wii-windows-success-abi.yml',
                     'wii-v995-windows-original-success.yml'):
            flow=(HERE.parent.parent/'.github/workflows'/name).read_text(encoding='utf-8')
            self.assertNotIn('windows_success_alarm_full_build_v1401.py',flow)

    def test_workflow_private_gate_and_cleanup(self):
        flow=(HERE.parent.parent/'.github/workflows/wii-v1401-windows-alarm-owner.yml').read_text(encoding='utf-8')
        for marker in ('needs: source-gates',
                       "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
                       "contains(github.event.head_commit.message, '[v1401-owner-run]')",
                       'cancel-in-progress: false',
                       'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
                       '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                       'windows_success_alarm_full_build_v1401.py',
                       'Remove original inputs and generated code',
                       'if: always()','test_windows_success_alarm_build_v1401.py',
                       'test_windows_success_alarm_owner_v1401.py'):
            self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)


if __name__=='__main__':
    unittest.main()
