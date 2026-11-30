#!/usr/bin/env python3
"""Default-off V1420 Windows original code wireless-callsite installer tests."""
import inspect
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import prepare_windows_success_frontier_v1420 as a
from windows_transfer_prefix_v751 import plan

HERE=Path(__file__).resolve().parent


def fixture(root):
    d=root/'nWiiRuntime/include/undercover'
    d.mkdir(parents=True)
    for name in ('v831_private_callback_frontier.h',
                 'wii_callback_frontier_v829.h'):
        (d/name).write_text('#pragma once\n')
    # Static V1047 suffix is authenticated after V1403's installer executes.
    name='wii_third_alarm_suffix_v1047.h'
    (d/name).write_text((HERE/name).read_text(encoding='utf-8'),encoding='utf-8')
    private=d/'v958_private_second_ack.h'
    private.write_text(a.THIRD_ROUTE+a.GATE+a.THIRD_MODE+
                       a.ALARM_MODE+a.CALLBACK_MODE+a.TIME_MODE)
    return d,private


class WindowsFrontierStage(unittest.TestCase):
    def test_existing_owner_predecessor_installs_original_frontier_header(self):
        p=plan('os-si-handler-time',False,False,False,handler_return=True)
        for stage in (
            ('callback_time_observer','prepare_v813_callback_time.py'),
            ('callback_frontier_observer','prepare_v831_callback_frontier.py')):
            self.assertIn(stage,p.observers)
        self.assertLess(
            p.observers.index(('callback_time_observer','prepare_v813_callback_time.py')),
            p.observers.index(('callback_frontier_observer','prepare_v831_callback_frontier.py')))
        import prepare_v1113_postalarm_frontier as original
        body=inspect.getsource(original.install)
        for key in ('verify_resume','verify_direct','audit_native',
                    'patch_label','render(C,resume,expected,stops)',
                    'postalarm frontier geometry'):
            with self.subTest(key=key):
                self.assertIn(key,body)

    def test_header_identity_must_be_preinstalled_by_original_predecessor(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,_=fixture(root)
            with patch.object(a,'preflight_time',return_value=None):
                a.preflight(root,HERE)
                for name in ('v831_private_callback_frontier.h',
                             'wii_callback_frontier_v829.h'):
                    p=d/name
                    p.unlink()
                    with self.assertRaisesRegex(ValueError,'Windows V1420 frontier predecessor'):
                        a.preflight(root,HERE)
                    p.write_text('#pragma once\n')
                # V1047 must NOT be required until install_time has run.
                suffix=d/'wii_third_alarm_suffix_v1047.h'
                suffix.unlink()
                a.preflight(root,HERE)
                with self.assertRaisesRegex(ValueError,'Windows V1420 frontier predecessor'):
                    a.validate_time(root,HERE)
                suffix.write_text((HERE/suffix.name).read_text(encoding='utf-8'))
                a.validate_time(root,HERE)
                suffix.write_text('#pragma once\n')
                with self.assertRaisesRegex(ValueError,'Windows V1420 frontier predecessor'):
                    a.validate_time(root,HERE)

    def test_composes_v1403_then_v1113_with_exact_private_gate(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,private=fixture(root)
            suffix=d/'wii_third_alarm_suffix_v1047.h'
            suffix.unlink()
            order=[]
            def earlier(*args):
                order.append('V1403')
                suffix.write_text((HERE/suffix.name).read_text(encoding='utf-8'))
                a.validate_time(root)
            def frontier(*args):
                order.append('V1113')
                a.validate_time(root)
                self.assertEqual(private.read_text().count(a.TIME_MODE),1)
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_time',side_effect=earlier),
                  patch.object(a,'install_frontier',side_effect=frontier)):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1403','V1113'])
            original=private.read_text()
            for bad in (
                original.replace(a.THIRD_MODE,''),
                original.replace(a.ALARM_MODE,''),
                original.replace(a.CALLBACK_MODE,''),
                original.replace(a.TIME_MODE,''),
                original.replace(a.GATE,''),
                original.replace(a.THIRD_ROUTE,''),
                original+a.FRONTIER_MODE,
                original+a.TIME_MODE):
                private.write_text(bad)
                with self.assertRaisesRegex(ValueError,'Windows V1420 private identity'):
                    a.validate_time(root)
            private.write_text(original)
            a.validate_time(root)

    def test_private_input_refusal_and_public_log_redaction(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('postalarm frontier identity')),
                         'postalarm_frontier_identity')
        with TemporaryDirectory() as td:
            root=Path(td);fixture(root)
            with self.assertRaisesRegex(ValueError,'Windows V1420 original input size'):
                a.install('untrusted',b'elf',root,HERE)


if __name__=='__main__':
    unittest.main()
