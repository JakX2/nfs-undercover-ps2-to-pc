#!/usr/bin/env python3
"""Original-free Windows V1402 private callback install composition tests."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import prepare_windows_success_callback_v1402 as a
from windows_transfer_prefix_v751 import plan

HERE=Path(__file__).resolve().parent


def setup(root):
    d=root/'nWiiRuntime/include/undercover'
    d.mkdir(parents=True)
    (d/'v807_private_callback_prefix.h').write_text('#pragma once\n')
    (d/'wii_callback_prefix_v800.h').write_text('#pragma once\n')
    (d/'v958_private_second_ack.h').write_text(
        '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'
        '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n'
        +a.THIRD_MODE+a.ALARM_MODE)
    return d


class WindowsCallbackOriginalFree(unittest.TestCase):
    def test_exact_predecessor_installer_order(self):
        p=plan('os-si-handler-time',False,False,False,handler_return=True)
        for expected in (
            ('alarm_return_observer','prepare_v786_alarm_return.py'),
            ('alarm_suffix_observer','prepare_v789_alarm_suffix.py'),
            ('callback_prefix_observer','prepare_v807_callback_prefix.py'),
        ):
            self.assertIn(expected,p.observers)
        self.assertLess(
            p.observers.index(('alarm_return_observer','prepare_v786_alarm_return.py')),
            p.observers.index(('callback_prefix_observer','prepare_v807_callback_prefix.py')),
        )

    def test_preflight_has_original_compiler_save_identity(self):
        with TemporaryDirectory() as td:
            root=Path(td);d=setup(root)
            with patch.object(a,'preflight_alarm',return_value=None):
                a.preflight(root,HERE)
                (d/'v807_private_callback_prefix.h').unlink()
                with self.assertRaisesRegex(ValueError,'Windows V1402 callback predecessor'):
                    a.preflight(root,HERE)
                (d/'v807_private_callback_prefix.h').write_text('#pragma once\n')
                (d/'wii_callback_prefix_v800.h').unlink()
                with self.assertRaisesRegex(ValueError,'Windows V1402 callback predecessor'):
                    a.preflight(root,HERE)

    def test_v1401_then_v1097_and_duplicate_refusal(self):
        with TemporaryDirectory() as td:
            root=Path(td);d=setup(root);order=[]
            def earlier(*_):
                order.append('V1401')
            def callback(*_):
                order.append('V1097')
                a.validate_alarm_mode(root)
                self.assertTrue((d/'v807_private_callback_prefix.h').is_file())
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_alarm',side_effect=earlier),
                  patch.object(a,'install_callback',side_effect=callback)):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1401','V1097'])
            private=d/'v958_private_second_ack.h'
            old=private.read_text()
            for mutation in (
                old.replace(a.THIRD_MODE,''),
                old.replace(a.ALARM_MODE,''),
                old.replace('#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n',''),
                old+a.CALLBACK_MODE,
            ):
                private.write_text(mutation)
                with self.assertRaisesRegex(ValueError,'Windows V1402 private identity'):
                    a.validate_alarm_mode(root)
            private.write_text(old)
            a.validate_alarm_mode(root)

    def test_source_has_private_original_checks_and_bounded_refusal(self):
        from inspect import getsource
        import prepare_v1097_after_alarm
        source=getsource(prepare_v1097_after_alarm.install)
        for required in ('verify_alarm_identity','verify_indirect','audit_native',
                         'callback_render','prefix_header','suffix_line'):
            self.assertIn(required,source)
        self.assertEqual(a.public_reason(ValueError('secret guest PC: 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('postalarm identity')),'postalarm_identity')
        with TemporaryDirectory() as td:
            root=Path(td);setup(root)
            with self.assertRaisesRegex(ValueError,'Windows V1402 original input size'):
                a.install('untrusted',b'elf',root,HERE)


if __name__=='__main__':
    unittest.main()
