#!/usr/bin/env python3
"""Original-free Windows V1421 wireless setter/unlock staging contracts."""
import inspect
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import prepare_windows_success_wireless_v1421 as a
from windows_transfer_prefix_v751 import plan

HERE=Path(__file__).resolve().parent


def fixture(root):
    d=root/'nWiiRuntime/include/undercover'
    d.mkdir(parents=True)
    for name in ('v847_private_wireless_wrapper.h',
                 'wii_wireless_wrapper_v844.h',
                 'v831_private_callback_frontier.h'):
        (d/name).write_text('#pragma once\n')
    name='wii_third_alarm_suffix_v1047.h'
    (d/name).write_bytes((HERE/name).read_bytes())
    private=d/'v958_private_second_ack.h'
    private.write_text(a.THIRD_ROUTE+a.GATE+a.THIRD_MODE+a.ALARM_MODE+
                       a.CALLBACK_MODE+a.TIME_MODE+a.FRONTIER_MODE)
    return d,private


class WindowsWirelessStage(unittest.TestCase):
    def test_owner_predecessor_installed_original_wireless_identity(self):
        p=plan('os-si-handler-time',False,False,False,handler_return=True)
        a1=('callback_frontier_observer','prepare_v831_callback_frontier.py')
        a2=('wireless_wrapper_observer','prepare_v847_wireless_wrapper.py')
        self.assertIn(a1,p.observers)
        self.assertIn(a2,p.observers)
        self.assertLess(p.observers.index(a1),p.observers.index(a2))
        import prepare_v1119_postalarm_wireless as original
        body=inspect.getsource(original.install)
        for key in ('verify_resume','verify_direct','audit_native',
                    'render_frontier','wrapper_plan','postalarm wireless identity',
                    'postalarm wireless coverage'):
            with self.subTest(key=key):
                self.assertIn(key,body)

    def test_existing_authenticated_wrapper_header_is_required(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,_=fixture(root)
            with patch.object(a,'preflight_frontier',return_value=None):
                a.preflight(root,HERE)
                for name in ('v847_private_wireless_wrapper.h',
                             'wii_wireless_wrapper_v844.h',
                             'v831_private_callback_frontier.h'):
                    p=d/name
                    p.unlink()
                    with self.assertRaisesRegex(ValueError,'Windows V1421 wireless predecessor'):
                        a.preflight(root,HERE)
                    p.write_text('#pragma once\n')
                suffix=d/'wii_third_alarm_suffix_v1047.h'
                suffix.unlink()
                a.preflight(root,HERE)
                with self.assertRaisesRegex(ValueError,'Windows V1421 wireless predecessor'):
                    a.validate_frontier(root,HERE)
                suffix.write_bytes((HERE/suffix.name).read_bytes())
                a.validate_frontier(root,HERE)
                suffix.write_text('#pragma once\n')
                with self.assertRaisesRegex(ValueError,'Windows V1421 wireless predecessor'):
                    a.validate_frontier(root,HERE)

    def test_exact_v1420_to_v1119_and_private_macro_fail_closed(self):
        with TemporaryDirectory() as td:
            root=Path(td);_,private=fixture(root);order=[]
            def earlier(*args):
                order.append('V1420')
                a.validate_frontier(root)
            def wireless(*args):
                order.append('V1119')
                a.validate_frontier(root)
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_frontier',side_effect=earlier),
                  patch.object(a,'install_wireless',side_effect=wireless)):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1420','V1119'])
            baseline=private.read_text()
            for variant in (
                baseline.replace(a.THIRD_ROUTE,''),
                baseline.replace(a.GATE,''),
                baseline.replace(a.THIRD_MODE,''),
                baseline.replace(a.ALARM_MODE,''),
                baseline.replace(a.CALLBACK_MODE,''),
                baseline.replace(a.TIME_MODE,''),
                baseline.replace(a.FRONTIER_MODE,''),
                baseline+a.FRONTIER_MODE,
                baseline+a.WIRELESS_MODE):
                private.write_text(variant)
                with self.assertRaisesRegex(ValueError,'Windows V1421 private identity'):
                    a.validate_frontier(root)
            private.write_text(baseline)
            a.validate_frontier(root)

    def test_private_input_and_public_log_redaction(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('postalarm wireless identity')),
                         'postalarm_wireless_identity')
        with TemporaryDirectory() as td:
            root=Path(td);fixture(root)
            with self.assertRaisesRegex(ValueError,'Windows V1421 original input size'):
                a.install('untrusted',b'elf',root,HERE)


if __name__=='__main__':
    unittest.main()
