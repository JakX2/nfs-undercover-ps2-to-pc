#!/usr/bin/env python3
"""Default-off Windows V1402 callback original owner gate/source checks."""
import inspect
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from windows_full_build_v426 import build,BuildError,callback_activation_contract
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

    def test_compile_and_launch_callback_activation_contract(self):
        with TemporaryDirectory() as td:
            base=Path(td)
            directory=base/'nWiiRuntime/include/undercover'
            directory.mkdir(parents=True)
            private=directory/'v958_private_second_ack.h'
            macros=(
                '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n',
                '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n',
                '#define UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD 1\n',
                '#define UNDERCOVER_V1048_PRIVATE_THIRD_ALARM 1\n',
                '#define UNDERCOVER_V1095_PRIVATE_AFTER_ALARM 1\n',
            )
            text='#pragma once\n'+''.join(macros)
            private.write_text(text,encoding='utf-8')
            flags=dict.fromkeys((
                'UNDERCOVER_V1028_THIRD_TRANSFER',
                'UNDERCOVER_V1400_SUCCESS_THIRD',
                'UNDERCOVER_V1048_THIRD_ALARM',
                'UNDERCOVER_V1095_AFTER_ALARM',
            ),'1')
            callback_activation_contract(base)
            callback_activation_contract(base,flags)
            for macro in macros:
                with self.subTest(macro=macro):
                    private.write_text(text.replace(macro,''),encoding='utf-8')
                    with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                        callback_activation_contract(base,flags)
                    private.write_text(text+macro,encoding='utf-8')
                    with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                        callback_activation_contract(base)
            private.write_text(text,encoding='utf-8')
            for key in flags:
                with self.subTest(flag=key):
                    for invalid in ('','0','true',None):
                        changed=flags.copy()
                        if invalid is None:
                            changed.pop(key)
                        else:
                            changed[key]=invalid
                        with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                            callback_activation_contract(base,changed)
            with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                callback_activation_contract(base,[])
            private.unlink()
            with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                callback_activation_contract(base)

    def test_owner_build_checks_arming_before_native_config_and_launch(self):
        source=inspect.getsource(build)
        self.assertIn('callback_activation_contract(generated,include_time=owner_native_success_time)',source)
        self.assertIn('callback_activation_contract(generated,env,include_time=owner_native_success_time)',source)
        self.assertLess(source.index('callback_activation_contract(generated,include_time=owner_native_success_time)'),
                        source.index("run_stage('native_config'"))
        self.assertLess(source.index('callback_activation_contract(generated,env,include_time=owner_native_success_time)'),
                        source.index("rc=command([exe,dol,config]"))

    def test_real_native_build_compiles_required_callback_route(self):
        src=inspect.getsource(build)
        self.assertIn(" /DUNDERCOVER_V1402_EXPECT_CALLBACK=1",src)
        self.assertIn("if owner_native_success_callback else ''",src)
        code=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        self.assertIn('#include "v958_private_second_ack.h"',code)
        self.assertIn('#if defined(UNDERCOVER_V1402_EXPECT_CALLBACK)',code)
        for macro in (
            'UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE',
            'UNDERCOVER_V1049_PRIVATE_ABI_PROVEN',
            'UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD',
            'UNDERCOVER_V1048_PRIVATE_THIRD_ALARM',
            'UNDERCOVER_V1095_PRIVATE_AFTER_ALARM',
        ):
            self.assertIn('!defined('+macro+')',code)
        self.assertIn('#error "Original V1402 callback compile activation missing"',code)
        self.assertIn('V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0',code)
        self.assertLess(code.index('if(third_postalarm_enabled()){'),
                        code.index('V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0'))
        self.assertLess(code.index('V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0'),
                        code.index('    if(third_active()){'))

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
