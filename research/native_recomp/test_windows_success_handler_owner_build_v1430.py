#!/usr/bin/env python3
"""Original-free V1430 Windows native callback/handler return source contracts."""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import prepare_windows_success_handler_return_v1430 as a
import windows_success_handler_full_build_v1430 as owner
import windows_success_handler_return_v1430 as audit
import windows_full_build_v426 as driver
HERE=Path(__file__).resolve().parent

def fixture(root):
    d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
    for n in ('v850_private_callback_return.h','v868_private_handler_suffix.h',
              'v919_private_handler_epilogue.h','v920_private_handler_resume.h',
              'wii_callback_return_v846.h','wii_handler_suffix_guard_v868.h',
              'wii_handler_index_branch_v911.h'):
        (d/n).write_text('#pragma once\n')
    private=d/'v958_private_second_ack.h'
    private.write_text(''.join(a.BASE))
    return d,private

class WindowsHandlerOwner(unittest.TestCase):
    def test_composes_exact_authenticated_original_installers(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,p=fixture(root);order=[]
            def run_suffix(*args):order.append('V1422')
            def run_return(*args):
                order.append('V1134');p.write_text(p.read_text()+a.RETURN_MODE)
            def run_handler(*args):
                order.append('V1141');p.write_text(p.read_text()+a.HANDLER_MODE)
            def run_handler_return(*args):
                order.append('V1146');p.write_text(p.read_text()+a.HANDLER_RETURN_MODE)
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_suffix',side_effect=run_suffix),
                  patch.object(a,'install_return',side_effect=run_return),
                  patch.object(a,'install_handler',side_effect=run_handler),
                  patch.object(a,'install_handler_return',side_effect=run_handler_return)):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1422','V1134','V1141','V1146'])
            a.validate_modes(root,additional=(a.RETURN_MODE,a.HANDLER_MODE,a.HANDLER_RETURN_MODE))
            baseline=p.read_text()
            for variant in (baseline.replace(a.WIRELESS_MODE,''),
                            baseline.replace(a.SUFFIX_MODE,''),
                            baseline.replace(a.RETURN_MODE,''),
                            baseline.replace(a.HANDLER_MODE,''),
                            baseline+a.HANDLER_MODE):
                p.write_text(variant)
                with self.assertRaisesRegex(ValueError,'Windows V1430 private identity'):
                    a.validate_modes(root,additional=(a.RETURN_MODE,a.HANDLER_MODE,a.HANDLER_RETURN_MODE))

    def test_original_private_predecessor_and_existing_label_geometry(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,p=fixture(root)
            with patch.object(a,'preflight_suffix',return_value=None):
                a.preflight(root,HERE)
                (d/'v920_private_handler_resume.h').unlink()
                with self.assertRaisesRegex(ValueError,'Windows V1430 handler predecessor'):
                    a.preflight(root,HERE)
        import prepare_v1134_postalarm_return as r
        import prepare_v1141_postalarm_handler as h
        import prepare_v1146_postalarm_handler_return as e
        for module,needle in ((r,'postalarm return identity'),(h,'held handler identity'),
                              (e,'held return identity')):
            self.assertIn(needle,inspect.getsource(module.install))

    def test_driver_owner_modes_and_gated_workflow(self):
        src=inspect.getsource(driver.build)
        self.assertIs(inspect.signature(driver.build).parameters['owner_native_success_handler_return'].default,False)
        for marker in ("raise BuildError('success_handler_return_scope')",
                       "run_stage('success_handler_return_observer',",
                       'prepare_windows_success_handler_return_v1430.py',
                       "env.update(UNDERCOVER_V1132_POSTALARM_RETURN='1'",
                       "UNDERCOVER_V1145_POSTALARM_HANDLER_RETURN='1'",
                       'inspect_success_handler_return(raw,rc',
                       'from windows_success_handler_return_v1430 import diagnostic as handler_time_diagnostic'):
            self.assertIn(marker,src)
        source=inspect.getsource(owner.main)
        for marker in ('owner_native_success_handler_return=True',
                       'owner_native_success_suffix=True','owner_native_success_wireless=True',
                       'owner_native_success_alarm=True', 'owner_native_success_callback=True'):
            self.assertIn(marker,source)
        self.assertFalse(audit.inspect(b'',0)[1])
        flow=(HERE.parents[1]/'.github/workflows/wii-v1430-windows-handler-owner.yml').read_text()
        for marker in ('needs: source-gates','os: [windows-2022, ubuntu-latest]',
                       "'[v1430-owner-run]'",'595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                       'windows_success_handler_full_build_v1430.py',
                       'test_windows_success_handler_owner_build_v1430.py',
                       'Remove original inputs and generated code',
                       'if: always()','cancel-in-progress: false'):
            self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)

    def test_fail_closed_scope_and_private_refusals(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('held return identity')),'held_return_identity')
        with TemporaryDirectory() as td:
            root=Path(td)/'owner-root';root.mkdir();fixture(root);work=Path(td)/'owner-work'
            with patch.object(driver.os,'name','nt'):
                for wrong in (True,1):
                    with self.assertRaisesRegex(driver.BuildError,'success_handler_return_scope'):
                        driver.build(root,work,b'test',b'elf',scope='os-si-handler-time',
                                     owner_native_success_handler_return=wrong)
            self.assertFalse(work.exists())
            # A build under its upstream checkout must still be rejected first.
            with patch.object(driver.os,'name','nt'):
                with self.assertRaisesRegex(driver.BuildError,'fresh_work'):
                    driver.build(root,root/'nested-work',b'not-game',b'elf',
                                 scope='os-si-handler-time',owner_native_success_handler_return=True)

            with self.assertRaisesRegex(ValueError,'Windows V1430 original input size'):
                a.install('untrusted',b'elf',root,HERE)

if __name__=='__main__':
    unittest.main()
