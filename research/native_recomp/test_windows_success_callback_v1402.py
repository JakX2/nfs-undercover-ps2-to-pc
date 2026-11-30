#!/usr/bin/env python3
"""Original-free V1402 successful Windows callback-prefix mutation audit."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_success_callback_v1402 import inspect,diagnostic,CALLBACK,FAULT,refusal_category,INACTIVE
from windows_success_alarm_v1401 import HANDOFF,ALARM
from test_windows_success_third_v1400 import sample
from audit_v1031_third_transfer import RESULT as THIRD

PREFIX=sample()+HANDOFF+b'\n'+ALARM+b'\n'
SUCCESS=PREFIX+CALLBACK+b'\n'


class WindowsSuccessCallback(unittest.TestCase):
    def test_exact_native_prefix_and_public_filter(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1402_WINDOWS_SUCCESS_CALLBACK exit=zero '
            'v1401_alarm_prefix_valid=1 original_callback_prefix=1 '
            'token_held=1 boot_verified=0')
        self.assertTrue(diagnostic(CALLBACK))
        self.assertTrue(diagnostic(b'V1095_AFTER_ALARM_FAULT route=2 prefix=1 stage=2'))
        for malformed in (
            CALLBACK+b' extra=1',
            b'V1095_AFTER_ALARM_FAULT route=7 prefix=1 stage=2',
            b'V1095_AFTER_ALARM_FAULT route=2 prefix=5 stage=2',
            b'V1095_AFTER_ALARM_FAULT route=2 prefix=1 stage=3',
            b'V1095_AFTER_ALARM_FAULT guest_pc=0x80000000',
            b'V1095_AFTER_ALARM_FAULT route=2 prefix=1 stage=2 guest_pc=0x80000000',
        ):
            with self.subTest(diagnostic=malformed):
                self.assertFalse(diagnostic(malformed))

    def test_original_alarm_prefix_is_independent_of_callback_failure(self):
        fault=b'V1095_AFTER_ALARM_FAULT route=2 prefix=1 stage=2'
        for raw,rc,timeout,status in (
            (PREFIX,0,False,'zero'),
            (PREFIX+fault+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (PREFIX+CALLBACK.replace(b'writes=4',b'writes=5')+b'\n',0,False,'zero'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (PREFIX+b'V1095_EARLY\n'+CALLBACK+b'\n',0,False,'zero'),
            (PREFIX+CALLBACK+b'\n'+CALLBACK+b'\n',0,False,'zero'),
        ):
            with self.subTest(status=status,tail=raw[-90:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok)
                self.assertIn(f'exit={status} v1401_alarm_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_callback_prefix=0 token_held=0 boot_verified=0'),row)

    def test_forged_prefix_and_wrong_order_refuse(self):
        tampered=(
            SUCCESS.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=0'),
            SUCCESS.replace(HANDOFF,HANDOFF.replace(b'first=1',b'first=0')),
            SUCCESS.replace(ALARM,ALARM.replace(b'token=3',b'token=2')),
            SUCCESS.replace(b'changed=0',b'changed=1'),
            SUCCESS.replace(THIRD,CALLBACK+b'\n'+THIRD),
            SUCCESS.replace(ALARM,ALARM+b'\n'+ALARM),
            SUCCESS.replace(HANDOFF,ALARM+b'\n'+HANDOFF),
            CALLBACK+b'\n',
            PREFIX.replace(ALARM,b'V1048_ALARM_INVALID')+CALLBACK+b'\n',
        )
        for raw in tampered:
            with self.subTest(tail=raw[-100:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok)
                self.assertIn('v1401_alarm_prefix_valid=0 ',row)

    def test_owner_callback_inactive_is_failure_only_not_a_success_marker(self):
        raw=PREFIX+INACTIVE+b'\n'
        row,ok=inspect(raw,126,False)
        self.assertFalse(ok)
        self.assertIn('v1401_alarm_prefix_valid=1',row)
        self.assertIn('original_callback_prefix=0',row)
        self.assertTrue(diagnostic(INACTIVE))
        self.assertEqual(refusal_category(raw,126,False),'callback_disabled')
        for bad in (INACTIVE+b' guest_pc=0x80000000', INACTIVE.replace(b'env=0',b'env=1'),
                    INACTIVE.replace(b'compiled=1',b'compiled=0')):
            with self.subTest(bad=bad):
                self.assertFalse(diagnostic(bad))
                self.assertFalse(inspect(PREFIX+bad+b'\n',126,False)[1])

    def test_bounded_failure_categories_do_not_disclose_original_values(self):
        fault=b'V1095_AFTER_ALARM_FAULT route=2 prefix=1 stage=2'
        cases=(
            (PREFIX,0,False,'callback_absent'),
            (PREFIX+CALLBACK.replace(b'writes=4',b'writes=5')+b'\n',0,False,'callback_metadata'),
            (SUCCESS+b'EXTRA\n',0,False,'callback_extra'),
            (PREFIX+fault+b'\n',126,False,'callback_fault'),
            (PREFIX+INACTIVE+b'\n',126,False,'callback_disabled'),
            (PREFIX+b'[CALL] 0x80000000 lr=0x80000000\n',0,False,'trace_tail'),
            (PREFIX+b'BAD\n',0,False,'other_tail'),
            (PREFIX,0,True,'timeout'),
            (PREFIX,126,False,'nonzero_exit'),
            (SUCCESS.replace(ALARM,b'V1048_ALARM_INVALID'),0,False,'alarm_cardinality'),
            (SUCCESS.replace(b'changed=0',b'changed=1'),0,False,'alarm_prefix'),
            (CALLBACK+b'\n'+PREFIX,0,False,'early_callback'),
        )
        for raw,rc,expired,reason in cases:
            with self.subTest(reason=reason):
                self.assertEqual(refusal_category(raw,rc,expired),reason)
                self.assertNotIn('0x',reason)
        for args in ((b'',0,'false'),('str',0,False),(b'',1.0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(invalid=str(args)[:40]),self.assertRaises(ValueError):
                refusal_category(*args)

    def test_source_workflow_cannot_run_private_originals(self):
        from pathlib import Path
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1402-windows-callback-source.yml').read_text(encoding='utf-8')
        for marker in ('os: [windows-2022, ubuntu-latest]',
                       'test_windows_success_third_v1400.py',
                       'test_windows_success_alarm_v1401.py',
                       'test_windows_success_callback_v1402.py',
                       'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            with self.subTest(required=marker):
                self.assertIn(marker,flow)
        for forbidden in ('owner-original','WII_ORIGINAL_DOL_ID',
                          'WII_ORIGINAL_ELF_ID','owner-staging',
                          'upload-artifact','download-artifact'):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden,flow)

    def test_argument_and_size_contract(self):
        for args in ((b'',0,'false'),('str',0,False),(b'',1.0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:40]),self.assertRaises(ValueError):
                inspect(*args)


if __name__=='__main__':
    unittest.main()
