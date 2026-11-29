#!/usr/bin/env python3
"""Original-free Windows V1450 original third dispatcher owner mode source."""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import prepare_windows_success_dispatch_v1450 as a
import windows_success_dispatch_full_build_v1450 as owner
import windows_success_dispatch_v1450 as audit
import windows_full_build_v426 as driver
HERE=Path(__file__).resolve().parent

class WindowsThirdDispatchOwner(unittest.TestCase):
    def test_exact_original_dispatcher_and_device_trace_are_reused(self):
        import prepare_v1161_held_dispatch as original
        source=inspect.getsource(original.install)
        for marker in ('held dispatcher identity','held dispatcher trace',
                       'held dispatcher coverage','audit_native','verify_indirect',
                       'wii_irq_return_witness_v482.h'):
            self.assertIn(marker,source)
        self.assertIs(a.install_dispatch,original.install)

    def test_preflight_requires_original_dispatcher_device_headers(self):
        with TemporaryDirectory() as td:
            root=Path(td);d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
            names=('v667_private_si_dispatch_expectations.h',
                   'wii_second_si_dispatch_v944.h','wii_si_dispatch_v667.h',
                   'wii_irq_return_witness_v482.h')
            for n in names:(d/n).write_text('#pragma once\n')
            with patch.object(a,'preflight_rfi',return_value=None):
                a.preflight(root,HERE)
                for n in names:
                    (d/n).unlink()
                    with self.assertRaisesRegex(ValueError,'Windows V1450 dispatcher predecessor'):
                        a.preflight(root,HERE)
                    (d/n).write_text('#pragma once\n')

    def test_installer_is_exclusively_after_verified_rfi(self):
        from prepare_windows_success_handler_return_v1430 import (
            BASE,RETURN_MODE,HANDLER_MODE,HANDLER_RETURN_MODE
        )
        with TemporaryDirectory() as td:
            root=Path(td);d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
            private=d/'v958_private_second_ack.h'
            private.write_text(''.join(BASE)+RETURN_MODE+HANDLER_MODE+
                               HANDLER_RETURN_MODE+a.RFI_MODE)
            order=[]
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_rfi',side_effect=lambda *v:order.append('V1440')),
                  patch.object(a,'install_dispatch',side_effect=lambda *v:order.append('V1161'))):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1440','V1161'])
            private.write_text(private.read_text()+a.DISPATCH_MODE)
            with self.assertRaisesRegex(ValueError,'Windows V1430 private identity'):
                with (patch.object(a,'preflight',return_value=None),
                      patch.object(a,'install_rfi',return_value=None)):
                    a.install(b'dol',b'elf',root,HERE)

    def test_default_off_wrapper_driver_and_workflow(self):
        src=inspect.getsource(driver.build)
        self.assertIs(inspect.signature(driver.build).parameters['owner_native_success_dispatch'].default,False)
        for marker in ("raise BuildError('success_dispatch_scope')",
                       "run_stage('success_dispatch_observer',",
                       'prepare_windows_success_dispatch_v1450.py',
                       "env['UNDERCOVER_V1158_HELD_DISPATCH']='1'",
                       'inspect_success_dispatch(raw,rc',
                       'from windows_success_dispatch_v1450 import diagnostic as handler_time_diagnostic'):
            self.assertIn(marker,src)
        source=inspect.getsource(owner.main)
        for marker in ('owner_native_success_dispatch=True',
                       'owner_native_success_rfi=True',
                       'owner_native_success_handler_return=True',
                       'owner_native_success_suffix=True',
                       'owner_native_success_wireless=True'):
            self.assertIn(marker,source)
        self.assertFalse(audit.inspect(b'',0)[1])
        flow=(HERE.parents[1]/'.github/workflows/wii-v1450-windows-dispatch-owner.yml').read_text()
        for marker in ('needs: source-gates','os: [windows-2022, ubuntu-latest]',
                       "'[v1450-owner-run]'",'595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                       'windows_success_dispatch_full_build_v1450.py',
                       'test_windows_success_dispatch_owner_build_v1450.py',
                       'Remove original inputs and generated code',
                       'if: always()','cancel-in-progress: false'):
            self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)

    def test_fail_closed_scope_and_public_private_refusals(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('held dispatcher identity')),'held_dispatcher_identity')
        with TemporaryDirectory() as td:
            root=Path(td)/'owner-root';root.mkdir();work=Path(td)/'owner-work'
            with patch.object(driver.os,'name','nt'):
                for invalid in (True,1):
                    with self.assertRaisesRegex(driver.BuildError,'success_dispatch_scope'):
                        driver.build(root,work,b'not-game',b'elf',scope='os-si-handler-time',
                                     owner_native_success_dispatch=invalid)
            self.assertFalse(work.exists())
            # A build under its upstream checkout must still be rejected first.
            with patch.object(driver.os,'name','nt'):
                with self.assertRaisesRegex(driver.BuildError,'fresh_work'):
                    driver.build(root,root/'nested-work',b'not-game',b'elf',
                                 scope='os-si-handler-time',owner_native_success_dispatch=True)

            with self.assertRaisesRegex(ValueError,'Windows V1450 original input size'):
                a.install('untrusted',b'elf',root,HERE)

if __name__=='__main__':
    unittest.main()
