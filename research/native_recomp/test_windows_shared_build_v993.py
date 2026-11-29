#!/usr/bin/env python3
"""Original-free Windows V993 builder scope, provenance and isolation gates."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build
from windows_shared_full_build_v993 import main

HERE = Path(__file__).resolve().parent


class WindowsSharedCompletionBuild(unittest.TestCase):
    def test_explicit_nondefault_mode_and_owner_predecessor(self):
        src = inspect.getsource(build)
        signature = str(inspect.signature(build))
        self.assertIn('owner_native_shared_post_ack=False', signature)
        self.assertIn("raise BuildError('shared_post_ack_scope')", src)
        self.assertIn('not owner_native_post_ack or owner_native_second_time or', src)
        self.assertIn('owner_native_second_frontier or owner_progression_matrix or', src)
        self.assertIn("run_stage('post_ack_shared_observer',", src)
        self.assertIn("'prepare_windows_shared_completion_v993.py'", src)
        self.assertIn("env['UNDERCOVER_V989_SHARED_COMPLETION']='1'", src)
        self.assertIn("env['UNDERCOVER_V958_SECOND_ACK']='1'", src)
        self.assertIn("env['UNDERCOVER_V967_POST_ACK']='1'", src)
        self.assertIn('inspect_shared_post_ack(raw,rc,launch_status[', src)
        self.assertIn('from windows_shared_completion_v993 import diagnostic as handler_time_diagnostic', src)
        self.assertLess(src.index("run_stage('second_ack_observer',"),
                        src.index("run_stage('post_ack_shared_observer',"))
        self.assertLess(src.index('elif owner_native_shared_post_ack:\n            row,ok=inspect_shared_post_ack('),
                        src.index('elif owner_native_post_ack:\n            row,ok=inspect_post_ack('))
        self.assertLess(src.index('elif owner_native_shared_post_ack:\n                from windows_shared_completion_v993'),
                        src.index('elif owner_native_post_ack:\n                from windows_post_ack_v970'))
        self.assertEqual(src.count("env['UNDERCOVER_V989_SHARED_COMPLETION']='1'"), 1)

    def test_shared_time_uses_only_v1012_mixed_si_host_profile(self):
        # The original V970 no-response route used all four absent ports.
        # V993 must not make the successful shared-time branch unreachable
        # by accidentally reusing that host-only profile.
        from write_si_profile_v1012 import render
        from windows_startup_scope_v434 import requires_si_profile, launch_flags
        source = (HERE / 'windows_full_build_v426.py').read_text(encoding='utf-8')
        # requires_si_profile normalizes external original scopes to
        # os-dsp-return, which already stages the SI profile by default.
        # V993 changes only its fixed port response, not the scope gate.
        self.assertTrue(requires_si_profile('os-si-handler-time'))
        self.assertEqual(launch_flags('os-si-handler-time').get('UNDERCOVER_V512_SI'),'1')
        self.assertIn('if requires_si_profile(scope):',source)
        self.assertNotIn('if requires_si_profile(scope) or owner_native_shared_post_ack:',source)
        self.assertIn(
            "install_si(generated,host);install_tick(generated,'runtime',host);install_profile(generated,host)",
            (HERE / 'prepare_v520_si_entry.py').read_text(encoding='utf-8'))
        absent = render('absent')
        mixed = render('port1-present')
        self.assertEqual(mixed, absent.replace('port1=absent', 'port1=090000'))
        self.assertEqual(mixed.count('port0=absent'), 1)
        self.assertEqual(mixed.count('port2=absent'), 1)
        self.assertEqual(mixed.count('port3=absent'), 1)
        self.assertIn("if owner_native_shared_post_ack:\n            # Successful-response shared completion", source)
        self.assertIn("from write_si_profile_v1012 import render as render_si_profile", source)
        self.assertIn("si_bytes=render_si_profile('port1-present').encode('ascii')", source)
        self.assertIn("else:\n            si_bytes=b'UNDERCOVER_SI_PROFILE_V1", source)
        self.assertIn('with profile.open(\'xb\') as f:f.write(si_bytes)', source)
        self.assertIn('V993_WINDOWS_SI_PROFILE cold_port0_absent=1 port1_present=1 synthetic=1 boot_verified=0', source)
        self.assertNotIn("UNDERCOVER_RUN_V1012_SI_PROFILE", source)

    def test_legacy_windows_cli_and_predecessors_remain_unchanged(self):
        src = (HERE / 'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn(
            'a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)',
            src,
        )
        self.assertNotIn("p.add_argument('--owner-native-shared-post-ack'", src)
        for workflow in (
            'wii-v960-windows-original-second-ack.yml',
            'wii-v970-windows-original-post-ack.yml',
            'wii-v975-windows-original-time.yml',
            'wii-v981-windows-original-frontier.yml',
        ):
            s = (HERE.parent.parent / '.github/workflows' / workflow).read_text(encoding='utf-8')
            with self.subTest(workflow=workflow):
                self.assertNotIn('windows_shared_full_build_v993.py', s)
                self.assertNotIn('--owner-native-shared-post-ack', s)

    def test_private_cli_reuses_full_builder_and_has_bounded_errors(self):
        wrapper = inspect.getsource(main)
        self.assertIn("owner_native_shared_post_ack=True", wrapper)
        self.assertIn("owner_native_post_ack=True", wrapper)
        self.assertIn("scope='os-si-handler-time'", wrapper)
        self.assertIn('owner_native_rfi=True', wrapper)
        self.assertIn('owner_native_second_vector=True', wrapper)
        self.assertIn('owner_native_second_dispatch=True', wrapper)
        self.assertIn('owner_native_second_ack=True', wrapper)
        self.assertIn('except BuildError as exc:', wrapper)
        self.assertIn("V993_WINDOWS_FAILED reason=host_error", wrapper)
        self.assertNotIn('original_execution=1', wrapper)
        self.assertNotIn('boot_verified=1', wrapper)

    def test_source_only_owner_workflow_requires_explicit_private_gate(self):
        s = (HERE.parent.parent / '.github/workflows/wii-v993-windows-original-shared-completion.yml').read_text(encoding='utf-8')
        self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'", s)
        self.assertIn("contains(github.event.head_commit.message, '[v993-owner-run]')", s)
        self.assertIn('needs: source-gates', s)
        self.assertIn("group: wii-v993-source-${{ github.ref }}-${{ github.event_name }}-${{ matrix.os }}", s)
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'push' }}", s)
        self.assertIn("group: wii-v993-owner-${{ github.ref }}-${{ github.sha }}", s)
        self.assertIn('cancel-in-progress: false', s)
        self.assertIn('WII_ORIGINAL_DOL_ID', s)
        self.assertIn('WII_ORIGINAL_ELF_ID', s)
        self.assertIn('windows_shared_full_build_v993.py', s)
        self.assertIn('Remove original inputs and generated code', s)
        self.assertIn('if: always()', s)
        self.assertNotIn('upload-artifact', s)


if __name__ == '__main__':
    unittest.main()
