#!/usr/bin/env python3
"""Original-free Windows V1403 owner OS-time mode integration contracts."""
import inspect
from pathlib import Path
import unittest

from windows_full_build_v426 import build
import windows_success_time_full_build_v1403 as owner
import windows_success_time_v1403 as audit

HERE=Path(__file__).resolve().parent


class WindowsTimeOwner(unittest.TestCase):
    def test_explicit_default_off_owner_scope_and_predecessors(self):
        src=inspect.getsource(build)
        for marker in (
            'owner_native_success_time=False',
            "raise BuildError('success_time_scope')",
            'not owner_native_success_callback',
            "run_stage('success_time_observer',",
            'prepare_windows_success_time_v1403.py',
            "env['UNDERCOVER_V1103_POSTALARM_TIME']='1'",
            "row,ok=inspect_success_time(raw,rc",
            'from windows_success_time_v1403 import diagnostic as handler_time_diagnostic',
            "run_stage('success_callback_observer',",
            "run_stage('success_alarm_observer',",
            "run_stage('success_third_observer',",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)
        self.assertFalse(audit.inspect(b'',0)[1])

    def test_wrapper_requires_entire_same_process_owner_chain(self):
        src=inspect.getsource(owner.main)
        for marker in (
            'owner_native_success_time=True',
            'owner_native_success_callback=True',
            'owner_native_success_alarm=True',
            'owner_native_success_third=True',
            'owner_native_transfer_abi=True',
            'owner_native_success_frontier=True',
            'owner_native_shared_post_ack=True',
            "scope='os-si-handler-time'",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)
        self.assertNotIn('--successful-response',src)

    def test_owner_gate_is_private_default_off_and_cleans_up(self):
        flow=(HERE.parents[1]/'.github/workflows/wii-v1403-windows-time-owner.yml').read_text(encoding='utf-8')
        for marker in (
            'needs: source-gates',
            "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
            "contains(github.event.head_commit.message, '[v1403-owner-run]')",
            'cancel-in-progress: false',
            'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
            '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
            'windows_success_time_full_build_v1403.py',
            'test_windows_success_time_v1403.py',
            'test_windows_success_time_build_v1403.py',
            'test_windows_success_time_owner_v1403.py',
            'Remove original inputs and generated code',
            'if: always()',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)
        for previous in ('wii-v1401-windows-alarm-owner.yml',
                         'wii-v1402-windows-callback-owner.yml'):
            src=(HERE.parents[1]/'.github/workflows'/previous).read_text(encoding='utf-8')
            self.assertNotIn('windows_success_time_full_build_v1403.py',src)


if __name__=='__main__':
    unittest.main()
