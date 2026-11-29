#!/usr/bin/env python3
"""Default-off V1400 private Windows route scope and installer tests."""
import inspect
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import prepare_windows_success_third_v1400 as prepare
from windows_full_build_v426 import build, BuildError
import windows_success_third_full_build_v1400 as owner

HERE=Path(__file__).resolve().parent


class WindowsSuccessThirdInstaller(unittest.TestCase):
    def test_scope_and_existing_owner_modes(self):
        src=inspect.getsource(build)
        for flag in (
            'owner_native_success_third=False','success_third_scope',
            'not owner_native_transfer_abi','not owner_native_success_frontier',
            "run_stage('success_third_observer',",
            'prepare_windows_success_third_v1400.py',
            'UNDERCOVER_V1028_THIRD_TRANSFER',
            'UNDERCOVER_V1400_SUCCESS_THIRD',
            'row,ok=inspect_success_third(raw,rc',
            'windows_success_third_v1400 import diagnostic as handler_time_diagnostic',
            "run_stage('success_frontier_observer',",
            ):
            with self.subTest(required=flag):
                self.assertIn(flag,src)
        from windows_full_build_v426 import transfer_abi_scope
        args=dict(frontier=True,time=True,post_ack=True,second_ack=True,
                  native_rfi=True,second_vector=True,second_dispatch=True,
                  shared=True,success=True,progression=False,synthetic=False,
                  scope='os-si-handler-time')
        self.assertIsNone(transfer_abi_scope(True,**args))
        for key in ('success','shared','frontier'):
            with self.subTest(missing=key),self.assertRaises(BuildError):
                transfer_abi_scope(True,**dict(args,**{key:False}))

    def test_owner_wrapper_is_isolated(self):
        source=inspect.getsource(owner.main)
        for expected in ('owner_native_success_third=True',
                         'owner_native_transfer_abi=True',
                         'owner_native_success_frontier=True',
                         'owner_native_shared_post_ack=True',
                         "scope='os-si-handler-time'"):
            self.assertIn(expected,source)
        self.assertNotIn('--successful-response',source)
        for path in ('wii-windows-success-abi.yml',
                     'wii-v1040-windows-original-abi.yml',
                     'wii-v995-windows-original-success.yml'):
            flow=(HERE.parent.parent/'.github/workflows'/path).read_text(encoding='utf-8')
            self.assertNotIn('windows_success_third_full_build_v1400.py',flow)

    def test_private_mode_requires_exact_abi_predecessors(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            dest=root/'nWiiRuntime/include/undercover'
            dest.mkdir(parents=True)
            private=dest/'v958_private_second_ack.h'
            old=('#define UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER 1\n'
                 '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'
                 '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n')
            private.write_text(old,encoding='utf-8')
            prepare.enable_private(root)
            self.assertIn(prepare.PROOF+prepare.MODE,private.read_text())
            with self.assertRaisesRegex(ValueError,'Windows V1400 private identity'):
                prepare.enable_private(root)
            private.write_text(old.replace(prepare.PROOF,''),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'Windows V1400 private identity'):
                prepare.enable_private(root)
            private.unlink()
            with self.assertRaisesRegex(ValueError,'Windows V1400 private identity'):
                prepare.enable_private(root)

    def test_install_composes_authentic_root_before_own_gate(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);dest=root/'nWiiRuntime/include/undercover'
            dest.mkdir(parents=True)
            private=dest/'v958_private_second_ack.h'
            order=[]
            def earlier(*args):
                order.append('V995')
            def third(*args):
                order.append('V1029')
                private.write_text(
                    '#define UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER 1\n'
                    '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'
                    '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n')
            with (patch.object(prepare,'preflight_995',return_value=None),
                  patch.object(prepare,'install_995',side_effect=earlier),
                  patch.object(prepare,'install_third',side_effect=third)):
                prepare.install(b'original-fixture',b'elf-fixture',root)
            self.assertEqual(order,['V995','V1029'])
            self.assertIn(prepare.MODE,private.read_text())
            with self.assertRaisesRegex(ValueError,'Windows V1400 original input size'):
                prepare.install('not-bytes',b'elf',root)
            self.assertEqual(prepare.public_reason(ValueError('undisclosed guest address')),'other')

    def test_owner_ci_never_runs_on_ordinary_push(self):
        flow=(HERE.parent.parent/'.github/workflows/wii-v1400-windows-success-third.yml').read_text(encoding='utf-8')
        for field in (
            'needs: source-gates',
            "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
            "contains(github.event.head_commit.message, '[v1400-owner-run]')",
            'cancel-in-progress: false',
            'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
            '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
            'windows_success_third_full_build_v1400.py',
            'Remove original inputs and generated code',
            'if: always()',
            "test_windows_success_third_v1400.py",
            "test_windows_success_third_build_v1400.py",
        ):
            self.assertIn(field,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)



if __name__=='__main__':
    unittest.main()
