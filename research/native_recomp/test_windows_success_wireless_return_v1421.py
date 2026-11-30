#!/usr/bin/env python3
"""Original-free Windows V1421 exact wireless setter return audit tests."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_wireless_return_v1421 import (
    inspect,diagnostic,WIRELESS,
)
from windows_success_wireless_frontier_v1420 import FRONTIER
from windows_success_time_v1403 import TIME
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import HANDOFF,ALARM
from test_windows_success_third_v1400 import sample
from audit_v1031_third_transfer import RESULT as THIRD

PREFIX=sample()+HANDOFF+b'\n'+ALARM+b'\n'+CALLBACK+b'\n'+TIME+b'\n'+FRONTIER+b'\n'
SUCCESS=PREFIX+WIRELESS+b'\n'
FAULT=b'V1118_POSTALARM_WIRELESS_FAULT route=12 witness=0 stage=7'
SYNTHETIC=b'V1118_POSTALARM_WIRELESS_RETURN original_setter=1 original_unlock=1 changed=0 visits=11 stores=1 token=3 held=1 saved_fields=38 continuation_executed=0 boot_verified=0'


class WindowsSuccessWirelessReturn(unittest.TestCase):
    def test_exact_owner_return_and_bounded_diagnostic(self):
        row,ok=inspect(SUCCESS,0)
        self.assertTrue(ok,row)
        self.assertEqual(row,
            'V1421_WINDOWS_SUCCESS_WIRELESS exit=zero '
            'v1420_frontier_prefix_valid=1 original_wireless_return=1 '
            'token_held=1 boot_verified=0')
        self.assertEqual(WIRELESS,
            b'V1118_POSTALARM_WIRELESS_RETURN original_setter=1 '
            b'original_unlock=1 changed=0 visits=66 stores=12 token=3 held=1 '
            b'saved_fields=38 continuation_executed=0 boot_verified=0')
        self.assertNotEqual(WIRELESS,SYNTHETIC)
        for marker in (WIRELESS,SYNTHETIC,FAULT):
            with self.subTest(diagnostic=marker):
                self.assertTrue(diagnostic(marker))
                self.assertFalse(diagnostic(marker+b' guest_pc=0x80000000'))
        self.assertFalse(diagnostic(b'V1118_POSTALARM_WIRELESS_FAULT guest_pc=0x80000000'))
        self.assertFalse(diagnostic('not bytes'))

    def test_verified_frontier_survives_later_return_failure(self):
        for raw,rc,timeout,status in (
            (PREFIX,0,False,'zero'),
            (PREFIX+FAULT+b'\n',126,False,'other'),
            (SUCCESS,126,False,'other'),
            (SUCCESS,0,True,'timeout'),
            (PREFIX+SYNTHETIC+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'visits=66',b'visits=11')+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'stores=12',b'stores=1')+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'changed=0',b'changed=1')+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'token=3',b'token=4')+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'original_unlock=1',b'original_unlock=0')+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'boot_verified=0',b'boot_verified=1')+b'\n',0,False,'zero'),
            (PREFIX+WIRELESS.replace(b'continuation_executed=0',b'continuation_executed=1')+b'\n',0,False,'zero'),
            (SUCCESS+b'EXTRA\n',0,False,'zero'),
            (SUCCESS+WIRELESS+b'\n',0,False,'zero'),
            (PREFIX+b'V1118_EARLY\n'+WIRELESS+b'\n',0,False,'zero'),
        ):
            with self.subTest(rc=rc,timeout=timeout,tail=raw[-80:]):
                row,ok=inspect(raw,rc,timeout)
                self.assertFalse(ok,row)
                self.assertIn(f'exit={status} v1420_frontier_prefix_valid=1 ',row)
                self.assertTrue(row.endswith(
                    'original_wireless_return=0 token_held=0 boot_verified=0'),row)

    def test_forged_predecessors_and_reordering_refused(self):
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
            SUCCESS.replace(FRONTIER,FRONTIER.replace(b'writes=3',b'writes=1')),
            SUCCESS.replace(FRONTIER,FRONTIER+b'\n'+FRONTIER),
            SUCCESS.replace(FRONTIER,b'V1118_EARLY\n'+FRONTIER),
            SUCCESS.replace(FRONTIER,b'V1121_EARLY\n'+FRONTIER),
            SUCCESS.replace(FRONTIER,b'V1421_EARLY\n'+FRONTIER),
            WIRELESS+b'\n',
        )
        for raw in damaged:
            with self.subTest(tail=raw[-75:]):
                row,ok=inspect(raw,0)
                self.assertFalse(ok,row)
                self.assertIn('v1420_frontier_prefix_valid=0 ',row)


    def test_bounded_wireless_refusal_categories_and_masks(self):
        from windows_success_wireless_return_v1421 import (
            refusal_category, wireless_metadata_mask,
        )
        self.assertEqual(refusal_category(SUCCESS,0),'wireless_extra')
        samples=(
            (PREFIX,0,False,'wireless_absent',4),
            (PREFIX+FAULT+b'\n',126,False,'wireless_fault',0),
            (PREFIX+WIRELESS.replace(b'visits=66',b'visits=23')+b'\n',
             0,False,'wireless_metadata',1),
            (PREFIX+WIRELESS.replace(b'stores=12',b'stores=9')+b'\n',
             0,False,'wireless_metadata',2),
            (PREFIX+WIRELESS.replace(b'visits=66',b'visits=71').replace(
                b'stores=12',b'stores=15')+b'\n',
             0,False,'wireless_metadata',3),
            (PREFIX+WIRELESS.replace(b'changed=0',b'changed=1')+b'\n',
             0,False,'wireless_metadata',4),
            (PREFIX+WIRELESS.replace(b'original_unlock=1',b'original_unlock=0')+b'\n',
             0,False,'wireless_metadata',4),
            (PREFIX+WIRELESS+b'\nEXTRA\n',0,False,'wireless_extra',4),
            (PREFIX+WIRELESS+b'\n',126,False,'nonzero_exit',0),
            (PREFIX+WIRELESS+b'\n',0,True,'timeout',0),
            (PREFIX+b'[CALL] 0x80000000\n',0,False,'trace_tail',4),
            (PREFIX+b'GUEST_PC 0x80004000\n',0,False,'other_tail',4),
            (PREFIX.replace(FRONTIER,FRONTIER.replace(
                b'visits=23',b'visits=17'))+WIRELESS+b'\n',
             0,False,'frontier_cardinality',0),
            (PREFIX.replace(TIME,TIME.replace(
                b'leaves=3',b'leaves=2'))+WIRELESS+b'\n',
             0,False,'frontier_prefix',0),
            (PREFIX.replace(FRONTIER,b'V1118_EARLY\n'+FRONTIER)+WIRELESS+b'\n',
             0,False,'early_wireless',0),
        )
        for raw,rc,timeout,want,mask in samples:
            with self.subTest(want=want,mask=mask,raw=raw[-70:]):
                got=refusal_category(raw,rc,timeout)
                self.assertEqual(got,want)
                self.assertEqual(wireless_metadata_mask(raw,rc,timeout),mask)
                self.assertFalse(inspect(raw,rc,timeout)[1])

    def test_diagnostics_never_accept_unbounded_or_forged_inputs(self):
        from windows_success_wireless_return_v1421 import (
            refusal_category,wireless_metadata_mask,
        )
        for item in ((b'',0,'false'),(b'',1.0,False),
                     (b'',0,0),('not bytes',0,False),
                     (b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(item=str(item)[:30]),self.assertRaises(ValueError):
                refusal_category(*item)
            with self.subTest(item=str(item)[:30]),self.assertRaises(ValueError):
                wireless_metadata_mask(*item)

    def test_source_workflow_never_enables_owner_game_execution(self):
        flow=(Path(__file__).resolve().parents[2]/
              '.github/workflows/wii-v1421-windows-wireless-return-source.yml').read_text(encoding='utf-8')
        for marker in ('os: [windows-2022, ubuntu-latest]',
                       'test_windows_success_third_v1400.py',
                       'test_windows_success_alarm_v1401.py',
                       'test_windows_success_callback_v1402.py',
                       'test_windows_success_time_v1403.py',
                       'test_windows_success_wireless_frontier_v1420.py',
                       'test_windows_success_wireless_return_v1421.py',
                       'if ($LASTEXITCODE -ne 0) { exit 1 }'):
            with self.subTest(marker=marker):
                self.assertIn(marker,flow)
        for forbidden in ('owner-original','WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
                          'owner-staging','upload-artifact','download-artifact'):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden,flow)

    def test_input_contract(self):
        for a in ((b'',1.0,False),(b'',0,'false'),('str',0,False),
                  (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(args=str(a)[:40]),self.assertRaises(ValueError):
                inspect(*a)


if __name__=='__main__':
    unittest.main()
