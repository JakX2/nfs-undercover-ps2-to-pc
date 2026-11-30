#!/usr/bin/env python3
"""Original-free Windows V1403 failure-stage census and privacy tests."""
import unittest
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_original_fault_census_v1403 import profile
from test_windows_success_time_v1403 import PREFIX,SUCCESS
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import ALARM
from windows_success_time_v1403 import TIME


class WindowsOriginalFaultCensus(unittest.TestCase):
    def test_strict_stage_shapes_are_counted_without_claiming_boot(self):
        for raw,expect in (
            (b'', 'v1400=0 v1401=0 v1402=0 v1403=0'),
            (SUCCESS,'v1400=1 v1401=1 v1402=1 v1403=1'),
            (PREFIX,'v1400=1 v1401=1 v1402=1 v1403=0'),
        ):
            with self.subTest(length=len(raw)):
                row=profile(raw,0)
                self.assertIn(expect,row)
                self.assertTrue(row.endswith('raw_present='+str(int(bool(raw)))+' boot_verified=0'))
        self.assertIn('v1402=2',profile(SUCCESS+CALLBACK+b'\n',126))
        self.assertIn('v1401=2',profile(SUCCESS+ALARM+b'\n',126))
        self.assertIn('v1403=2',profile(SUCCESS+TIME+b'\n',126))
        for count in (1,11,71,256):
            row=profile(PREFIX.replace(CALLBACK,CALLBACK.replace(
                b'suffix_visits=2 ',f'suffix_visits={count} '.encode('ascii'))),0)
            self.assertIn('v1402=1',row)
        self.assertIn('v1402=0',profile(PREFIX.replace(CALLBACK,CALLBACK.replace(
            b'suffix_visits=2 ',b'suffix_visits=257 ')),0))

    def test_fixed_failure_families_only_and_no_guest_data(self):
        samples=(
            (b'V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0','callback_gate'),
            (b'V1103_POSTALARM_TIME_FAULT route=7 witness=2 stage=3','os_time'),
            (b'V958_ACK_INVALID kind=1 stage=2 reason=7 call_reason=1 visits=10','second_ack'),
            (b'V989_SHARED_REFUSAL guard=1 frame=1 depth=1 visits=20','shared_time'),
            (b'V1095_AFTER_ALARM_FAULT route=7 prefix=1 stage=1','callback'),
            (b'V1048_THIRD_ALARM_FAULT route=5 alarm=1 queue=3 stage=2','alarm'),
            (b'V1151_HELD_EPILOGUE_FAULT stage=8 reason=1 epilogue=3 reentry=9',
             'held_epilogue'),
            (b'V995_SUCCESS_FRONTIER_INVALID reason=2','si_frontier'),
        )
        for fault,family in samples:
            with self.subTest(fault_family=family):
                row=profile(PREFIX+fault+b'\n',126)
                self.assertIn('fault='+family+' exit=other ',row)
                self.assertNotIn('route=',row)
                self.assertNotIn('0x',row)
        row=profile(b'V1095_AFTER_ALARM_FAULT bad=0x80000000\n'+
                    b'V1103_POSTALARM_TIME_FAULT bad=0x80000000\n',126)
        self.assertIn('fault=multiple',row)
        self.assertNotIn('fault_mask=0',row)
        self.assertNotIn('0x',row)
        dual=profile(PREFIX+b'V989_SHARED_REFUSAL guard=1 frame=0 depth=0 visits=4\n'
                     +b'V958_ACK_INVALID kind=1 stage=2 reason=7 call_reason=1 visits=10\n',126)
        self.assertIn('fault=multiple',dual)
        self.assertIn('fault_mask=6',dual)
        self.assertNotIn('guard=',dual)
        self.assertIn('fault=none',profile(b'sensitive-guest-pc=0x80000000\n',126))

    def test_exit_classes_and_bounded_input(self):
        for rc,expired,klass in (
            (0,False,'zero'),(126,False,'other'),(-1,False,'exception'),
            (0xc0000005,False,'exception'),(0,True,'timeout'),
        ):
            with self.subTest(rc=rc,expired=expired):
                self.assertIn('exit='+klass,profile(SUCCESS,rc,expired))
        for args in ((b'',1.0,False),('text',0,False),(b'',0,'false'),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(arg=str(args)[:30]),self.assertRaises(ValueError):
                profile(*args)

    def test_strict_owner_auditor_still_decides_result(self):
        from windows_full_build_v426 import build
        import inspect as introspect
        host=introspect.getsource(build)
        self.assertIn('windows_original_fault_census_v1403',host)
        self.assertIn("V1403_WINDOWS_TIME_DIAG reason=",host)
        self.assertIn('windows_original_prefix_census.summary(',host)
        self.assertLess(host.index('row,ok=inspect_success_time(raw,rc'),
                        host.index('from windows_original_fault_census_v1403'))
        path=Path(__file__).resolve().parents[2] / '.github/workflows/wii-v1403-windows-time-owner.yml'
        flow=path.read_text(encoding='utf-8')
        for needle in ('windows_original_fault_census_v1403.py',
                       'test_windows_original_fault_census_v1403.py',
                       "contains(github.event.head_commit.message, '[v1403-owner-run]')",
                       'cancel-in-progress: false',
                       'Remove original inputs and generated code',
                       'if: always()'):
            self.assertIn(needle,flow)
        self.assertNotIn('upload-artifact',flow)


if __name__=='__main__':
    unittest.main()
