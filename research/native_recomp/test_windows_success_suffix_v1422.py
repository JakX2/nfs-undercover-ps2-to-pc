#!/usr/bin/env python3
"""Original-free Windows V1422 post-wireless callback suffix mutation tests."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_suffix_v1422 import inspect,diagnostic,SUFFIX
from windows_success_wireless_return_v1421 import WIRELESS
from windows_success_wireless_frontier_v1420 import FRONTIER
from windows_success_time_v1403 import TIME
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import ALARM,HANDOFF
from test_windows_success_wireless_return_v1421 import SUCCESS as PREFIX
from audit_v1031_third_transfer import RESULT as THIRD

SUCCESS=PREFIX+SUFFIX+b'\n'
FAULT=b'V1123_POSTALARM_SUFFIX_FAULT route=15 witness=1 stage=10'
SYNTHETIC=b'V1123_POSTALARM_SUFFIX ordinal=4 target_class=0 visits=6 writes=0 polls=0 token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0'


class WindowsSuccessSuffix(unittest.TestCase):
    def test_exact_owner_suffix_and_redacted_diagnostics(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1422_WINDOWS_SUCCESS_SUFFIX exit=zero '
            'v1421_wireless_prefix_valid=1 original_callback_suffix=1 '
            'call_executed=0 boot_verified=0')
        self.assertEqual(SUFFIX,
            b'V1123_POSTALARM_SUFFIX ordinal=13 target_class=0 visits=37 '
            b'writes=0 polls=4 token=3 held=1 saved_fields=38 '
            b'call_executed=0 boot_verified=0')
        self.assertNotEqual(SUFFIX,SYNTHETIC)
        for marker in (SUFFIX,SYNTHETIC,FAULT):
            with self.subTest(diagnostic=marker):
                self.assertTrue(diagnostic(marker))
                self.assertFalse(diagnostic(marker+b' guest_pc=0x80000000'))
        for malformed in (
            b'V1123_POSTALARM_SUFFIX_FAULT route=12 witness=1 stage=10',
            b'V1123_POSTALARM_SUFFIX_FAULT route=15 witness=9 stage=10',
            b'V1123_POSTALARM_SUFFIX_FAULT route=15 witness=1 stage=11',
            b'V1127_POSTALARM_SUFFIX_CENSUS verified=1',
            b'V1422_WINDOWS_SUCCESS_SUFFIX original_callback_suffix=1',
            'not bytes',
        ):
            self.assertFalse(diagnostic(malformed))

    def test_wireless_prefix_survives_suffix_failure_but_cannot_claim_success(self):
        cases=(
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,-1,False,'exception'),
            (SUCCESS,0xc0000005,False,'exception'),
            (SUCCESS,0,True,'timeout'),
            (PREFIX+SYNTHETIC+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'ordinal=13',b'ordinal=4')+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'visits=37',b'visits=36')+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'polls=4',b'polls=3')+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'writes=0',b'writes=1')+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'token=3',b'token=2')+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'call_executed=0',b'call_executed=1')+b'\n',0,False,'zero'),
            (PREFIX+SUFFIX.replace(b'boot_verified=0',b'boot_verified=1')+b'\n',0,False,'zero'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (SUCCESS+SUFFIX+b'\n',0,False,'zero'),
            (PREFIX+b'V1123_PREMATURE\n'+SUFFIX+b'\n',0,False,'zero'),
        )
        for raw,rc,timeout,status in cases:
            with self.subTest(exit=status,tail=raw[-80:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={status} v1421_wireless_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_callback_suffix=0 call_executed=0 boot_verified=0'),row)

    def test_prior_original_code_proof_and_order_cannot_be_forged(self):
        # Fail if the shared callback witness changes and this mutation becomes inert.
        self.assertNotEqual(CALLBACK, CALLBACK.replace(b'writes=8',b'writes=9'))
        damaged=(
            SUCCESS.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=0'),
            SUCCESS.replace(b'changed=0',b'changed=1',1),
            SUCCESS.replace(HANDOFF,HANDOFF.replace(b'first=1',b'first=0')),
            SUCCESS.replace(ALARM,ALARM.replace(b'token=3',b'token=2')),
            SUCCESS.replace(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=9')),
            SUCCESS.replace(TIME,TIME.replace(b'polls=1',b'polls=0')),
            SUCCESS.replace(FRONTIER,FRONTIER.replace(b'visits=23',b'visits=4')),
            SUCCESS.replace(WIRELESS,WIRELESS.replace(b'visits=66',b'visits=11')),
            SUCCESS.replace(WIRELESS,WIRELESS.replace(b'stores=12',b'stores=1')),
            SUCCESS.replace(WIRELESS,WIRELESS+b'\n'+WIRELESS),
            SUCCESS.replace(WIRELESS,b'V1123_EARLY\n'+WIRELESS),
            SUCCESS.replace(WIRELESS,b'V1127_EARLY\n'+WIRELESS),
            SUCCESS.replace(WIRELESS,b'V1422_EARLY\n'+WIRELESS),
            SUFFIX+b'\n',
        )
        for raw in damaged:
            with self.subTest(tail=raw[-85:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1421_wireless_prefix_valid=0 ',row)

    def test_source_workflow_original_free_on_two_platforms(self):
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1422-windows-suffix-source.yml').read_text(encoding='utf-8')
        for required in ('os: [windows-2022, ubuntu-latest]',
                         'test_windows_success_third_v1400.py',
                         'test_windows_success_alarm_v1401.py',
                         'test_windows_success_callback_v1402.py',
                         'test_windows_success_time_v1403.py',
                         'test_windows_success_wireless_frontier_v1420.py',
                         'test_windows_success_wireless_return_v1421.py',
                         'test_windows_success_suffix_v1422.py',
                         'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            with self.subTest(required=required):
                self.assertIn(required,flow)
        for forbidden in ('owner-original','WII_ORIGINAL_DOL_ID',
                          'WII_ORIGINAL_ELF_ID','owner-staging',
                          'upload-artifact','download-artifact'):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden,flow)

    def test_argument_and_size_contract(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:40]),self.assertRaises(ValueError):
                inspect(*args)


if __name__=='__main__':
    unittest.main()
