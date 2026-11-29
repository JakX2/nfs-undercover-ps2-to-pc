#!/usr/bin/env python3
"""Original-free Windows V1401 owner-alarm installer composition tests."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import prepare_windows_success_alarm_v1401 as a
from prepare_v789_alarm_suffix import patch_private

HERE=Path(__file__).resolve().parent
BASE='#pragma once\nnamespace undercover::wii::v786 {\ninline constexpr int x=1;\n}\n'
CALLBACK=(0x80007000,(0x60000000,0x4e800020),(0x80004000,0x80004004))


def setup(root):
    directory=root/'nWiiRuntime/include/undercover'
    directory.mkdir(parents=True)
    (directory/'v958_private_second_ack.h').write_text(
        '#define UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER 1\n'
        '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'
        '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n'+a.THIRD_MODE)
    return directory


class SuccessfulAlarmInstaller(unittest.TestCase):
    def test_derives_exact_prior_owner_alarm_and_callback(self):
        with TemporaryDirectory() as td:
            root=Path(td);dest=setup(root)
            with (patch.object(a,'render_alarm',return_value=(0,0,BASE)),
                  patch.object(a,'callback_expectations',return_value=CALLBACK)):
                target=a.stage_alarm_identity(b'dol',b'elf',root)
            self.assertEqual(target.read_text(),patch_private(BASE,*CALLBACK))
            with self.assertRaisesRegex(ValueError,'Windows V1401 alarm identity destination'):
                a.stage_alarm_identity(b'dol',b'elf',root)
            target.unlink()
            prior=dest/'v958_private_second_ack.h'
            prior.write_text(prior.read_text().replace(a.THIRD_MODE,''))
            with self.assertRaisesRegex(ValueError,'Windows V1401 third identity'):
                a.stage_alarm_identity(b'dol',b'elf',root)
            prior.write_text(prior.read_text()+a.THIRD_MODE+a.ALARM_MODE)
            with self.assertRaisesRegex(ValueError,'Windows V1401 third identity'):
                a.stage_alarm_identity(b'dol',b'elf',root)

    def test_composes_v1400_before_v1048_and_cleans_failed_identity(self):
        for failure in (False,True):
            with self.subTest(alarm_fails=failure),TemporaryDirectory() as td:
                root=Path(td);dest=setup(root);order=[]
                def third(*_):
                    order.append('third')
                    self.assertFalse((dest/'v786_private_alarm.h').exists())
                def alarm(*_):
                    order.append('alarm')
                    self.assertEqual((dest/'v786_private_alarm.h').read_text(),
                                     patch_private(BASE,*CALLBACK))
                    if failure:raise ValueError('third alarm coverage')
                    flags=dest/'v958_private_second_ack.h'
                    flags.write_text(flags.read_text()+a.ALARM_MODE)
                with (patch.object(a,'preflight',return_value=None),
                      patch.object(a,'install_third',side_effect=third),
                      patch.object(a,'render_alarm',return_value=(0,0,BASE)),
                      patch.object(a,'callback_expectations',return_value=CALLBACK),
                      patch.object(a,'install_alarm',side_effect=alarm)):
                    if failure:
                        with self.assertRaisesRegex(ValueError,'third alarm coverage'):
                            a.install(b'dol',b'elf',root)
                        self.assertFalse((dest/'v786_private_alarm.h').exists())
                    else:
                        a.install(b'dol',b'elf',root)
                        self.assertIn(a.ALARM_MODE,(dest/'v958_private_second_ack.h').read_text())
                self.assertEqual(order,['third','alarm'])

    def test_preflight_has_no_legacy_owner_staging(self):
        with TemporaryDirectory() as td:
            root=Path(td);dest=setup(root)
            with patch.object(a,'preflight_third',return_value=None):
                a.preflight(root,HERE)
                (dest/'v786_private_alarm.h').write_text(BASE)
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
