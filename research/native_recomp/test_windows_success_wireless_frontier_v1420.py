#!/usr/bin/env python3
"""Original-free Windows V1420 next-wireless-callsite strict audit mutations."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_wireless_frontier_v1420 import (
    inspect,diagnostic,FRONTIER,FRONTIER_DIAG,FRONTIER_FAULT,
)
from windows_success_time_v1403 import TIME
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import HANDOFF,ALARM
from test_windows_success_third_v1400 import sample
from audit_v1031_third_transfer import RESULT as THIRD

PREFIX=sample()+HANDOFF+b'\n'+ALARM+b'\n'+CALLBACK+b'\n'+TIME+b'\n'
SUCCESS=PREFIX+FRONTIER+b'\n'
FAULT=b'V1111_POSTALARM_FRONTIER_FAULT route=10 witness=1 stage=6'
# Compact original-free instruction-effect fixture is NOT the authentic
# V1420 held-third-token route's observed 23-visit/3-write frontier.
# The historical 17-visit expectation was NOT measured on this route.
SYNTHETIC=b'V1111_POSTALARM_FRONTIER ordinal=3 visits=4 writes=1 zero_id=1 token=3 held=1 saved_fields=38 call_executed=0 boot_verified=0'


class WindowsSuccessWirelessFrontier(unittest.TestCase):
    def test_exact_owner_original_frontier_and_diagnostics(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1420_WINDOWS_SUCCESS_FRONTIER exit=zero '
            'v1403_time_prefix_valid=1 original_wireless_frontier=1 '
            'wireless_call_executed=0 boot_verified=0')
        self.assertEqual(FRONTIER,
            b'V1111_POSTALARM_FRONTIER ordinal=3 visits=23 writes=3 '
            b'zero_id=1 token=3 held=1 saved_fields=38 call_executed=0 '
            b'boot_verified=0')
        self.assertNotEqual(SYNTHETIC,FRONTIER)
        for marker in (FRONTIER,FAULT,SYNTHETIC):
            with self.subTest(diagnostic=marker):
                self.assertTrue(diagnostic(marker))
                self.assertFalse(diagnostic(marker+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V1111_POSTALARM_FRONTIER_FAULT guest_pc=0x80000000'))
        self.assertFalse(diagnostic('not bytes'))

    def test_original_time_prefix_survives_frontier_failure(self):
        for raw,rc,timeout,status in (
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (PREFIX+SYNTHETIC+b'\n',0,False,'zero'),
            (PREFIX+FRONTIER.replace(b'visits=23',b'visits=4')+b'\n',0,False,'zero'),
            # The historical count no longer authenticates this held route.
            (PREFIX+FRONTIER.replace(b'visits=23',b'visits=17')+b'\n',0,False,'zero'),
            (PREFIX+FRONTIER.replace(b'writes=3',b'writes=1')+b'\n',0,False,'zero'),
            (PREFIX+FRONTIER.replace(b'ordinal=3',b'ordinal=5')+b'\n',0,False,'zero'),
            (PREFIX+FRONTIER.replace(b'token=3',b'token=2')+b'\n',0,False,'zero'),
            (PREFIX+FRONTIER.replace(b'call_executed=0',b'call_executed=1')+b'\n',0,False,'zero'),
            (PREFIX+FRONTIER.replace(b'boot_verified=0',b'boot_verified=1')+b'\n',0,False,'zero'),
            (SUCCESS+b'UNRECOGNIZED\n',0,False,'zero'),
            (SUCCESS+FRONTIER+b'\n',0,False,'zero'),
            (PREFIX+b'V1111_EARLY\n'+FRONTIER+b'\n',0,False,'zero'),
        ):
            with self.subTest(rc=rc,timeout=timeout,tail=raw[-80:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok)
                self.assertIn(f'exit={status} v1403_time_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_wireless_frontier=0 wireless_call_executed=0 boot_verified=0'),row)

    def test_prior_original_code_proof_cannot_be_forged(self):
        # Fail if the shared callback witness changes and this mutation becomes inert.
        self.assertNotEqual(CALLBACK, CALLBACK.replace(b'writes=8',b'writes=9'))
        damaged=(
            SUCCESS.replace(THIRD,b'V1028_THIRD_RETURN original_transfer=0'),
            SUCCESS.replace(b'changed=0',b'changed=1'),
            SUCCESS.replace(HANDOFF,HANDOFF.replace(b'first=1',b'first=0')),
            SUCCESS.replace(ALARM,ALARM.replace(b'token=3',b'token=2')),
            SUCCESS.replace(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=9')),
            SUCCESS.replace(TIME,TIME.replace(b'leaves=3',b'leaves=2')),
            SUCCESS.replace(ALARM,ALARM+b'\n'+ALARM),
            SUCCESS.replace(CALLBACK,CALLBACK+b'\n'+CALLBACK),
            SUCCESS.replace(TIME,TIME+b'\n'+TIME),
            SUCCESS.replace(TIME,b'V1111_EARLY\n'+TIME),
            SUCCESS.replace(TIME,b'V1114_EARLY\n'+TIME),
            SUCCESS.replace(TIME,b'V1420_EARLY\n'+TIME),
            FRONTIER+b'\n',
        )
        for raw in damaged:
            with self.subTest(tail=raw[-75:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1403_time_prefix_valid=0 ',row)

    def test_workflow_contains_no_original_game_execution(self):
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1420-windows-wireless-frontier-source.yml').read_text(encoding='utf-8')
        for marker in ('os: [windows-2022, ubuntu-latest]',
                       'test_windows_success_third_v1400.py',
                       'test_windows_success_alarm_v1401.py',
                       'test_windows_success_callback_v1402.py',
                       'test_windows_success_time_v1403.py',
                       'test_windows_success_wireless_frontier_v1420.py',
                       'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            with self.subTest(marker=marker):
                self.assertIn(marker,flow)
        for forbidden in ('owner-original','WII_ORIGINAL_DOL_ID',
                          'WII_ORIGINAL_ELF_ID','owner-staging',
                          'upload-artifact','download-artifact'):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden,flow)

    def test_bounded_input_contract(self):
        for args in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(args)[:40]),self.assertRaises(ValueError):
                inspect(*args)


if __name__=='__main__':
    unittest.main()
