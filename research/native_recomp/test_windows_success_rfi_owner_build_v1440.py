#!/usr/bin/env python3
"""Original-free Windows V1440 native pending-RFI owner mode regression gates."""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import prepare_windows_success_rfi_v1440 as a
import windows_success_rfi_full_build_v1440 as owner
import windows_success_rfi_v1440 as audit
import windows_full_build_v426 as driver
HERE=Path(__file__).resolve().parent

class WindowsThirdRfiOwner(unittest.TestCase):
    def test_private_predecessor_and_exact_linux_original_installer(self):
        import prepare_v1152_held_epilogue as original
        source=inspect.getsource(original.install)
        for marker in ('held epilogue identity','held epilogue coverage',
                       'held epilogue resume','audit_native','verify_direct',
                       'wii_third_pending_reentry_v1067.h'):
            self.assertIn(marker,source)
        self.assertIs(a.install_epilogue,original.install)

    def test_private_preflight_requires_full_original_vector_headers(self):
        with TemporaryDirectory() as td:
            root=Path(td);d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
            names=('v922_private_irq_return.h','v939_private_second_vector.h',
                   'v663_private_external_expectations.h',
                   'wii_second_si_dispatch_v944.h','wii_pending_external_reentry_v932.h')
            for n in names:(d/n).write_text('#pragma once\n')
            with patch.object(a,'preflight_handler',return_value=None):
                a.preflight(root,HERE)
                for n in names:
                    (d/n).unlink()
                    with self.assertRaisesRegex(ValueError,'Windows V1440 RFI predecessor'):
                        a.preflight(root,HERE)
                    (d/n).write_text('#pragma once\n')

    def test_install_chain_and_missing_original_handler_identity(self):
        with TemporaryDirectory() as td:
            root=Path(td);d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
            private=d/'v958_private_second_ack.h'
            from prepare_windows_success_handler_return_v1430 import (
                BASE,RETURN_MODE,HANDLER_MODE,HANDLER_RETURN_MODE
            )
            private.write_text(''.join(BASE)+(RETURN_MODE+HANDLER_MODE+HANDLER_RETURN_MODE))
            order=[]
            def earlier(*args):order.append('V1430')
            def rfi(*args):order.append('V1152')
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_handler',side_effect=earlier),
                  patch.object(a,'install_epilogue',side_effect=rfi)):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1430','V1152'])
            private.write_text(private.read_text()+a.RFI_MODE)
            with self.assertRaisesRegex(ValueError,'Windows V1430 private identity'):
                with (patch.object(a,'preflight',return_value=None),
                      patch.object(a,'install_handler',side_effect=earlier)):
                    a.install(b'dol',b'elf',root,HERE)

    def test_default_off_scope_wrapper_and_private_ci(self):
        src=inspect.getsource(driver.build)
        self.assertIs(inspect.signature(driver.build).parameters['owner_native_success_rfi'].default,False)
        for marker in ("raise BuildError('success_rfi_scope')",
                       "run_stage('success_rfi_observer',",
                       'prepare_windows_success_rfi_v1440.py',
                       "env['UNDERCOVER_V1151_HELD_EPILOGUE']='1'",
                       'inspect_success_rfi(raw,rc',
                       'from windows_success_rfi_v1440 import diagnostic as handler_time_diagnostic'):
            self.assertIn(marker,src)
        owner_source=inspect.getsource(owner.main)
        for marker in ('owner_native_success_rfi=True',
                       'owner_native_success_handler_return=True',
                       'owner_native_success_suffix=True',
                       'owner_native_success_wireless=True',
                       'owner_native_success_alarm=True',
                       'owner_native_success_callback=True'):
            self.assertIn(marker,owner_source)
        self.assertFalse(audit.inspect(b'',0)[1])
        flow=(HERE.parents[1]/'.github/workflows/wii-v1440-windows-rfi-owner.yml').read_text()
        for marker in ('needs: source-gates','os: [windows-2022, ubuntu-latest]',
                       "'[v1440-owner-run]'",'595f176f1d24cc54ff2e8389feed12d7fb553cc2',
                       'windows_success_rfi_full_build_v1440.py',
                       'test_windows_success_rfi_owner_build_v1440.py',
                       'Remove original inputs and generated code',
                       'if: always()','cancel-in-progress: false'):
            self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)

    def test_invalid_mode_and_redacted_private_failure(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('held epilogue identity')),'held_epilogue_identity')
        with TemporaryDirectory() as td:
            root=Path(td)/'owner-root';root.mkdir();work=Path(td)/'owner-work'
            with patch.object(driver.os,'name','nt'):
                for invalid in (True,1):
                    with self.assertRaisesRegex(driver.BuildError,'success_rfi_scope'):
                        driver.build(root,work,b'not-game',b'elf',scope='os-si-handler-time',
                                     owner_native_success_rfi=invalid)
            self.assertFalse(work.exists())
            # A build under its upstream checkout must still be rejected first.
            with patch.object(driver.os,'name','nt'):
                with self.assertRaisesRegex(driver.BuildError,'fresh_work'):
                    driver.build(root,root/'nested-work',b'not-game',b'elf',
                                 scope='os-si-handler-time',owner_native_success_rfi=True)

            with self.assertRaisesRegex(ValueError,'Windows V1440 original input size'):
                a.install('untrusted',b'elf',root,HERE)

if __name__=='__main__':
    unittest.main()
