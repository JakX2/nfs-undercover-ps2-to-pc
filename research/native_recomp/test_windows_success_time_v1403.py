#!/usr/bin/env python3
"""Original-free Windows V1403 same-process OS-time callback witness mutations."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_success_time_v1403 import inspect,diagnostic,TIME
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import ALARM,HANDOFF
from test_windows_success_third_v1400 import sample
from audit_v1031_third_transfer import RESULT as THIRD

PREFIX=sample()+HANDOFF+b'\n'+ALARM+b'\n'+CALLBACK+b'\n'
SUCCESS=PREFIX+TIME+b'\n'
FAULT=b'V1103_POSTALARM_TIME_FAULT route=7 witness=2 stage=3'


class WindowsSuccessTime(unittest.TestCase):
    def test_exact_native_os_time_return_and_public_diagnostics(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1403_WINDOWS_SUCCESS_TIME exit=zero '
            'v1402_callback_prefix_valid=1 original_time_return=1 '
            'token_held=1 boot_verified=0')
        self.assertTrue(diagnostic(TIME))
        self.assertTrue(diagnostic(FAULT))
        for bad in (
            TIME+b' extra=1',
            FAULT+b' guest_pc=0x80000000',
            b'V1103_POSTALARM_TIME_FAULT route=6 witness=2 stage=3',
            b'V1103_POSTALARM_TIME_FAULT route=7 witness=8 stage=3',
            b'V1103_POSTALARM_TIME_FAULT route=7 witness=2 stage=5',
            b'V1103_POSTALARM_TIME_FAULT guest_pc=0x80000000',
        ):
            with self.subTest(diagnostic=bad):
                self.assertFalse(diagnostic(bad))

    def test_callback_prefix_survives_time_fault_timeout_or_suffix(self):
        for raw,rc,timeout,status in (
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (PREFIX+TIME.replace(b'leaves=3',b'leaves=2')+b'\n',0,False,'zero'),
            (PREFIX+TIME.replace(b'token=3',b'token=2')+b'\n',0,False,'zero'),
            (PREFIX+TIME.replace(b'polls=1',b'polls=0')+b'\n',0,False,'zero'),
            (PREFIX+TIME.replace(b'boot_verified=0',b'boot_verified=1')+b'\n',0,False,'zero'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (PREFIX+TIME+b'\n'+TIME+b'\n',0,False,'zero'),
            (PREFIX+b'V1103_PREMATURE\n'+TIME+b'\n',0,False,'zero'),
        ):
            with self.subTest(status=status,tail=raw[-85:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok)
                self.assertIn(f'exit={status} v1402_callback_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_time_return=0 token_held=0 boot_verified=0'),row)

    def test_original_predecessor_cannot_be_forged(self):
        damaged=(
            SUCCESS.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=0'),
            SUCCESS.replace(b'changed=0',b'changed=1'),
            SUCCESS.replace(HANDOFF,HANDOFF.replace(b'first=1',b'first=0')),
            SUCCESS.replace(ALARM,ALARM.replace(b'token=3',b'token=2')),
            SUCCESS.replace(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=9')),
            SUCCESS.replace(ALARM,ALARM+b'\n'+ALARM),
            SUCCESS.replace(CALLBACK,CALLBACK+b'\n'+CALLBACK),
            SUCCESS.replace(CALLBACK,TIME+b'\n'+CALLBACK),
            SUCCESS.replace(CALLBACK,b'V1107_PREMATURE\n'+CALLBACK),
            SUCCESS.replace(CALLBACK,b'V1403_PREMATURE\n'+CALLBACK),
            TIME+b'\n',
        )
        for raw in damaged:
            with self.subTest(tail=raw[-100:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok)
                self.assertIn('v1402_callback_prefix_valid=0 ',row)

    def test_source_workflow_is_original_free(self):
        from pathlib import Path
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1403-windows-time-source.yml').read_text(encoding='utf-8')
        for marker in ('os: [windows-2022, ubuntu-latest]',
                       'test_windows_success_callback_v1402.py',
                       'test_windows_success_time_v1403.py',
                       'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            with self.subTest(required=marker):
                self.assertIn(marker,flow)
        for forbidden in ('owner-original','WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
                          'owner-staging','upload-artifact','download-artifact'):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden,flow)

    def test_argument_and_size_contract(self):
        for values in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                       (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(values)[:40]),self.assertRaises(ValueError):
                inspect(*values)


if __name__=='__main__':
    unittest.main()
