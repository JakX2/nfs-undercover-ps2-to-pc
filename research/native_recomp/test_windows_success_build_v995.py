#!/usr/bin/env python3
"""Original-free Windows V995 builder scope, composition and isolation checks."""
import inspect
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from windows_full_build_v426 import build
from windows_success_full_build_v995 import main as owner_main
from prepare_windows_success_frontier_v995 import (
    install as prepare_success, callback_identity, stage_callback_identity,
    PUBLIC_REFUSALS, public_reason,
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
             patch('prepare_windows_success_frontier_v995.stage_callback_identity') as stage, \
             patch('prepare_windows_success_frontier_v995.linux_install') as native:
            prepare_success(b'\x00' * 16, b'\x00' * 32, root, HERE)
            verify.assert_called_once_with(root, HERE)
            stage.assert_called_once_with(root, HERE)
            native.assert_called_once_with(b'\x00' * 16, b'\x00' * 32,
                                           root, True, True, True)
        for log in (callback_sample(), transfer_sample()):
            self.assertTrue(inspect_success(log, 0)[1])

    def test_public_callback_header_staged_exactly_once_and_fail_closed(self):
        # The private generated image is represented by original-free temp
        # folders only. No DOL, ELF or translated source is needed.
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            host = base / 'host'
            dest = base / 'image/nWiiRuntime/include/undercover'
            host.mkdir()
            dest.mkdir(parents=True)
            source = host / 'wii_callback_identity_v796.h'
            public = (HERE / source.name).read_bytes()
            source.write_bytes(public)
            target, original = callback_identity(base / 'image', host)
            self.assertEqual(original, public)
            self.assertEqual(target, dest / source.name)
            self.assertEqual(stage_callback_identity(base / 'image', host), target)
            self.assertEqual(target.read_bytes(), public)
            self.assertIsNone(stage_callback_identity(base / 'image', host))
            target.write_bytes(b'wrong public identity')
            with self.assertRaisesRegex(ValueError, 'Windows V995 callback identity'):
                callback_identity(base / 'image', host)
            with self.assertRaisesRegex(ValueError, 'Windows V995 callback identity'):
                stage_callback_identity(base / 'image', host)
            target.unlink()
            source.write_bytes(b'')
            with self.assertRaises(ValueError):
                stage_callback_identity(base / 'image', host)
            source.write_bytes(public)

    def test_failed_install_restores_only_owned_public_header(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            host = base / 'host'
            dest = base / 'image/nWiiRuntime/include/undercover'
            host.mkdir()
            dest.mkdir(parents=True)
            header = host / 'wii_callback_identity_v796.h'
            header.write_bytes((HERE / header.name).read_bytes())
            with patch('prepare_windows_success_frontier_v995.preflight'), \
                 patch('prepare_windows_success_frontier_v995.linux_install',
                       side_effect=ValueError('private geometry refused')):
                with self.assertRaisesRegex(ValueError, 'private geometry refused'):
                    prepare_success(b'\x00' * 16, b'\x00' * 32, base / 'image', host)
            self.assertFalse((dest / header.name).exists())
            existing = stage_callback_identity(base / 'image', host)
            self.assertIsNotNone(existing)
            with patch('prepare_windows_success_frontier_v995.preflight'), \
                 patch('prepare_windows_success_frontier_v995.linux_install',
                       side_effect=ValueError('private geometry refused')):
                with self.assertRaises(ValueError):
                    prepare_success(b'\x00' * 16, b'\x00' * 32, base / 'image', host)
            self.assertEqual(existing.read_bytes(), header.read_bytes())
            self.assertIsNone(stage_callback_identity(base / 'image', host))

    def test_separate_owner_original_workflow_is_gated_private_and_bounded(self):
        path = (HERE.parent.parent / '.github/workflows' /
                'wii-v995-windows-original-success.yml')
        flow = path.read_text(encoding='utf-8')
        self.assertIn('needs: source-gates', flow)
        self.assertIn("'research/native_recomp/test_windows_success_frontier_v995.py'", flow)
        self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'", flow)
        self.assertIn("contains(github.event.head_commit.message, '[v995-owner-run]')", flow)
        self.assertIn("group: wii-v995-original-${{ github.ref }}-${{ github.sha }}", flow)
        self.assertIn('cancel-in-progress: false', flow)
        self.assertIn('WII_ORIGINAL_DOL_ID', flow)
        self.assertIn('WII_ORIGINAL_ELF_ID', flow)
        self.assertIn('windows_success_full_build_v995.py', flow)
        self.assertIn('595f176f1d24cc54ff2e8389feed12d7fb553cc2', flow)
        self.assertIn('V995_WINDOWS_SUCCESS_ROUTE installed=0 reason=', flow)
        self.assertIn('Remove original inputs and generated code', flow)
        self.assertIn('if: always()', flow)
        self.assertNotIn('upload-artifact', flow)
        self.assertNotIn('print(private', flow)

    def test_incomplete_windows_header_write_closes_then_cleans_up(self):
        class PartialWrite:
            def __init__(self, file):
                self.file = file
            def __enter__(self):
                self.file.__enter__()
                return self
            def __exit__(self, *args):
                return self.file.__exit__(*args)
            def write(self, data):
                return self.file.write(data[:1])

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            host = root / 'host'
            dest = root / 'generated/nWiiRuntime/include/undercover'
            host.mkdir()
            dest.mkdir(parents=True)
            name = 'wii_callback_identity_v796.h'
            (host / name).write_bytes((HERE / name).read_bytes())
            target = dest / name
            real_open = Path.open
            def injected_open(path, mode='r', *args, **kwargs):
                f = real_open(path, mode, *args, **kwargs)
                return PartialWrite(f) if path == target and mode == 'xb' else f

            with patch.object(Path, 'open', injected_open):
                with self.assertRaisesRegex(ValueError, 'Windows V995 callback identity'):
                    stage_callback_identity(root / 'generated', host)
            self.assertFalse(target.exists())
            self.assertEqual(stage_callback_identity(root / 'generated', host), target)
            self.assertEqual(target.read_bytes(), (host / name).read_bytes())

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
