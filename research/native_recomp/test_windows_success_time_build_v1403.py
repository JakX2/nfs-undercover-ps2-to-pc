#!/usr/bin/env python3
"""Original-free Windows V1403 original OS-time staging contracts."""
import inspect
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import prepare_windows_success_time_v1403 as a
from windows_transfer_prefix_v751 import plan

HERE=Path(__file__).resolve().parent


def fixture(root):
    d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
    for name in ('v813_private_callback_time.h','wii_callback_time_v810.h',
                 'v807_private_callback_prefix.h','wii_callback_prefix_v800.h'):
        (d/name).write_text('#pragma once\n')
    private=d/'v958_private_second_ack.h'
    private.write_text('#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'+a.GATE+
                       a.THIRD_MODE+a.ALARM_MODE+a.CALLBACK_MODE)
    return d,private


class WindowsTimeStage(unittest.TestCase):
    def test_predecessor_installer_owns_original_v813_identity(self):
        plan_=plan('os-si-handler-time',False,False,False,handler_return=True)
        for stage in (
            ('callback_prefix_observer','prepare_v807_callback_prefix.py'),
            ('callback_time_observer','prepare_v813_callback_time.py')):
            self.assertIn(stage,plan_.observers)
        self.assertLess(plan_.observers.index(('callback_prefix_observer','prepare_v807_callback_prefix.py')),
                        plan_.observers.index(('callback_time_observer','prepare_v813_callback_time.py')))
        import prepare_v1106_postalarm_time
        source=inspect.getsource(prepare_v1106_postalarm_time.install)
        for required in ('verify_resume','verify_direct','audit_native','prefix_render',
                         'time_header','postalarm time geometry'):
            self.assertIn(required,source)

    def test_time_header_must_be_preinstalled(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,_=fixture(root)
            with patch.object(a,'preflight_callback',return_value=None):
                a.preflight(root,HERE)
                for name in ('v813_private_callback_time.h','wii_callback_time_v810.h'):
                    p=d/name;p.unlink()
                    with self.assertRaisesRegex(ValueError,'Windows V1403 time predecessor'):
                        a.preflight(root,HERE)
                    p.write_text('#pragma once\n')

    def test_exact_v1402_then_v1106_and_negative_macro_modes(self):
        with TemporaryDirectory() as td:
            root=Path(td);_,private=fixture(root);order=[]
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_callback',side_effect=lambda *args:order.append('V1402')),
                  patch.object(a,'install_time',side_effect=lambda *args:(order.append('V1106'),a.validate_callback(root)))):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1402','V1106'])
            baseline=private.read_text()
            for variant in (
                baseline.replace(a.THIRD_MODE,''),
                baseline.replace(a.ALARM_MODE,''),
                baseline.replace(a.CALLBACK_MODE,''),
                baseline.replace(a.GATE,''),
                baseline+a.TIME_MODE):
                private.write_text(variant)
                with self.assertRaisesRegex(ValueError,'Windows V1403 private identity'):
                    a.validate_callback(root)
            private.write_text(baseline)
            a.validate_callback(root)

    def test_redact_and_reject_nonowner_source(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('postalarm time identity')),
                         'postalarm_time_identity')
        with TemporaryDirectory() as td:
            root=Path(td);fixture(root)
            with self.assertRaisesRegex(ValueError,'Windows V1403 original input size'):
                a.install('untrusted',b'elf',root,HERE)


if __name__=='__main__':
    unittest.main()
