#!/usr/bin/env python3
"""Original-free Windows V995 builder scope, composition and isolation checks."""
import inspect
import unittest
from pathlib import Path
from unittest.mock import patch
from windows_full_build_v426 import build
from windows_success_full_build_v995 import main as owner_main
from prepare_windows_success_frontier_v995 import (
    install as prepare_success, PUBLIC_REFUSALS, public_reason,
)
from windows_success_frontier_v995 import inspect as inspect_success
from test_windows_success_frontier_v995 import callback_sample, transfer_sample

HERE = Path(__file__).resolve().parent


class WindowsSuccessBuild(unittest.TestCase):
    def test_strict_opt_in_and_predecessor_flags(self):
        src = inspect.getsource(build)
        self.assertIn('owner_native_success_frontier=False', str(inspect.signature(build)))
        self.assertIn('if owner_native_shared_post_ack and not owner_native_success_frontier and (', src)
        self.assertIn("raise BuildError('success_frontier_scope')", src)
        self.assertIn('not owner_native_shared_post_ack or not owner_native_second_frontier or', src)
        self.assertIn("run_stage('success_frontier_observer',", src)
        self.assertIn("'prepare_windows_success_frontier_v995.py'", src)
        for flag in (
            "env['UNDERCOVER_V958_SECOND_ACK']='1'",
            "env['UNDERCOVER_V967_POST_ACK']='1'",
            "env['UNDERCOVER_V975_SECOND_TIME']='1'",
            "env['UNDERCOVER_V981_SECOND_FRONTIER']='1'",
            "UNDERCOVER_V989_SHARED_COMPLETION='1'",
            "UNDERCOVER_V995_SUCCESS_FRONTIER='1'",
        ):
            self.assertIn(flag, src)
        self.assertIn("row,ok=inspect_success_frontier(raw,rc,launch_status['expired'])", src)
        self.assertIn('from windows_success_frontier_v995 import diagnostic as handler_time_diagnostic', src)
        self.assertLess(src.index("run_stage('second_ack_observer',"),
                        src.index("run_stage('success_frontier_observer',"))
        self.assertLess(src.index("run_stage('success_frontier_observer',"),
                        src.index("run_stage('external_translation_audit',"))
        self.assertEqual(src.count("env['UNDERCOVER_V989_SHARED_COMPLETION']='1'"), 1)

    def test_private_installer_composes_existing_authentic_leaves(self):
        body = inspect.getsource(prepare_success)
        self.assertIn('preflight(root, host)', body)
        self.assertIn('linux_install(dol, elf, root, True, True, True)', body)
        self.assertIn('success callback geometry', PUBLIC_REFUSALS)
        self.assertEqual(public_reason(ValueError('success callback geometry')),
                         'success_callback_geometry')
        self.assertEqual(public_reason(ValueError('private guest address')), 'other')
        with self.assertRaises(ValueError):
            prepare_success(b'x', b'y', Path('/does-not-exist'))
        # Exercise the actual composition call using fully synthetic bytes.
        # Only private owner preflight may authorize translated game output.
        root = Path('/synthetic-only')
        with patch('prepare_windows_success_frontier_v995.preflight') as verify, \
             patch('prepare_windows_success_frontier_v995.linux_install') as native:
            prepare_success(b'\x00' * 16, b'\x00' * 32, root, HERE)
            verify.assert_called_once_with(root, HERE)
            native.assert_called_once_with(b'\x00' * 16, b'\x00' * 32,
                                           root, True, True, True)
        for log in (callback_sample(), transfer_sample()):
            self.assertTrue(inspect_success(log, 0)[1])

    def test_private_wrapper_does_not_change_older_workflows(self):
        wrapper = inspect.getsource(owner_main)
        for flag in (
            'owner_native_rfi=True', 'owner_native_second_vector=True',
            'owner_native_second_dispatch=True', 'owner_native_second_ack=True',
            'owner_native_post_ack=True', 'owner_native_second_time=True',
            'owner_native_second_frontier=True', 'owner_native_shared_post_ack=True',
            'owner_native_success_frontier=True',
        ):
            self.assertIn(flag, wrapper)
        self.assertIn("scope='os-si-handler-time'", wrapper)
        self.assertIn("V995_WINDOWS_FAILED reason=host_error", wrapper)
        src = (HERE / 'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertNotIn("p.add_argument('--owner-native-success-frontier'", src)
        for stage in ('second_frontier_observer', 'second_time_observer',
                      'post_ack_shared_observer'):
            self.assertIn(f"run_stage('{stage}',", src)
        for workflow in (
            'wii-v960-windows-original-second-ack.yml',
            'wii-v970-windows-original-post-ack.yml',
            'wii-v975-windows-original-time.yml',
            'wii-v981-windows-original-frontier.yml',
            'wii-v993-windows-original-shared-completion.yml',
        ):
            self.assertNotIn('windows_success_full_build_v995.py',
                             (HERE.parent.parent / '.github/workflows' / workflow).read_text())


if __name__ == '__main__':
    unittest.main()
