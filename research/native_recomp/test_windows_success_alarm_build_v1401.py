#!/usr/bin/env python3
"""Verify the existing original Windows V786/V789 alarm identity is reused."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import prepare_windows_success_alarm_v1401 as a
from prepare_v789_alarm_suffix import patch_private
from windows_transfer_prefix_v751 import plan

HERE=Path(__file__).resolve().parent
BASE='#pragma once\nnamespace undercover::wii::v786 {\ninline constexpr int x=1;\n}\n'
CALLBACK=(0x80007000,(0x60000000,0x4e800020),(0x80004000,0x80004004))
EXPECTED=patch_private(BASE,*CALLBACK)


def setup(root):
    directory=root/'nWiiRuntime/include/undercover'
    directory.mkdir(parents=True)
    (directory/'v958_private_second_ack.h').write_text(
        '#define UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER 1\n'
        '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'
        '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n'+a.THIRD_MODE)
    (directory/'v786_private_alarm.h').write_text(EXPECTED)
    return directory


class SuccessfulAlarmInstaller(unittest.TestCase):
    def test_owner_predecessor_installed_once_in_order(self):
        p=plan('os-si-handler-time',False,False,False,handler_return=True)
        v786=('alarm_return_observer','prepare_v786_alarm_return.py')
        v789=('alarm_suffix_observer','prepare_v789_alarm_suffix.py')
        self.assertIn(v786,p.observers)
        self.assertIn(v789,p.observers)
        self.assertLess(p.observers.index(v786),p.observers.index(v789))

    def test_exact_identity_verification_and_no_replacement(self):
        with TemporaryDirectory() as td:
            root=Path(td);dest=setup(root);target=dest/'v786_private_alarm.h'
            with (patch.object(a,'render_alarm',return_value=(0,0,BASE)),
                  patch.object(a,'callback_expectations',return_value=CALLBACK)):
                self.assertEqual(a.verify_alarm_identity(b'dol',b'elf',root),target)
                self.assertEqual(a.verify_alarm_identity(b'dol',b'elf',root),target)
                self.assertEqual(target.read_text(),EXPECTED)
                target.write_text(EXPECTED.replace('x=1','x=2'))
                with self.assertRaisesRegex(ValueError,'Windows V1401 alarm identity'):
                    a.verify_alarm_identity(b'dol',b'elf',root)
                target.write_text(EXPECTED)
                private=dest/'v958_private_second_ack.h'
                private.write_text(private.read_text().replace(a.THIRD_MODE,''))
                with self.assertRaisesRegex(ValueError,'Windows V1401 third identity'):
                    a.verify_alarm_identity(b'dol',b'elf',root)
                private.write_text(private.read_text()+a.THIRD_MODE+a.ALARM_MODE)
                with self.assertRaisesRegex(ValueError,'Windows V1401 third identity'):
                    a.verify_alarm_identity(b'dol',b'elf',root)

    def test_v1400_then_v1048_preserves_verified_header_after_failure(self):
        for failure in (False,True):
            with self.subTest(alarm_fails=failure),TemporaryDirectory() as td:
                root=Path(td);dest=setup(root);order=[]
                def third(*_):
                    order.append('third')
                    self.assertEqual((dest/'v786_private_alarm.h').read_text(),EXPECTED)
                def alarm(*_):
                    order.append('alarm')
                    self.assertEqual((dest/'v786_private_alarm.h').read_text(),EXPECTED)
                    if failure:raise ValueError('third alarm coverage')
                    private=dest/'v958_private_second_ack.h'
                    private.write_text(private.read_text()+a.ALARM_MODE)
                with (patch.object(a,'preflight',return_value=None),
                      patch.object(a,'install_third',side_effect=third),
                      patch.object(a,'render_alarm',return_value=(0,0,BASE)),
                      patch.object(a,'callback_expectations',return_value=CALLBACK),
                      patch.object(a,'install_alarm',side_effect=alarm)):
                    if failure:
                        with self.assertRaisesRegex(ValueError,'third alarm coverage'):
                            a.install(b'dol',b'elf',root)
                    else:
                        a.install(b'dol',b'elf',root)
                        self.assertIn(a.ALARM_MODE,(dest/'v958_private_second_ack.h').read_text())
                self.assertEqual(order,['third','alarm'])
                self.assertEqual((dest/'v786_private_alarm.h').read_text(),EXPECTED)

    def test_missing_header_and_public_redaction(self):
        with TemporaryDirectory() as td:
            root=Path(td);dest=setup(root)
            with patch.object(a,'preflight_third',return_value=None):
                a.preflight(root,HERE)
                (dest/'v786_private_alarm.h').unlink()
                with self.assertRaisesRegex(ValueError,'Windows V1401 alarm identity destination'):
                    a.preflight(root,HERE)
        with TemporaryDirectory() as td:
            root=Path(td);setup(root)
            with self.assertRaisesRegex(ValueError,'Windows V1401 original input size'):
                a.install('untrusted-dol',b'elf',root)
            self.assertEqual(a.public_reason(ValueError('undisclosed guest address')),'other')
            self.assertEqual(a.public_reason(ValueError('third alarm coverage')),'third_alarm_coverage')


if __name__=='__main__':
    unittest.main()
