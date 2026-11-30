#!/usr/bin/env python3
"""Original-free V1402 successful Windows callback-prefix mutation audit."""
import unittest
import re
from pathlib import Path
from windows_startup_scope_v434 import MAX_LOG
from windows_success_callback_v1402 import inspect,diagnostic,CALLBACK,FAULT,refusal_category,INACTIVE,callback_metadata_mask,callback_line_valid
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
            (PREFIX+CALLBACK.replace(b'writes=8',b'writes=9')+b'\n',0,False,'zero'),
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

    def test_original_callback_cardinality_matches_shared_witness(self):
        # The prior 9/4 expectation rejected a real V1095 terminal.
        from audit_v1101_postalarm import RESULT as shared_result
        self.assertIsNotNone(re.fullmatch(shared_result,CALLBACK))
        witness=(Path(__file__).with_name('wii_callback_prefix_v800.h')
                 .read_text(encoding='utf-8'))
        installer=(Path(__file__).with_name('prepare_v1097_after_alarm.py')
                   .read_text(encoding='utf-8'))
        self.assertIn('visits_!=P+S',witness)
        self.assertIn('writes_!=S+1u',witness)
        self.assertIn('len(prefix)!=6 or len(save)!=7',installer)
        self.assertIn(b'suffix_visits=2 visits=13 writes=8',CALLBACK)
        old=CALLBACK.replace(b'visits=13 writes=8',b'visits=9 writes=4')
        self.assertFalse(inspect(PREFIX+old+b'\n',0)[1])
        self.assertEqual(refusal_category(PREFIX+old+b'\n',0),'callback_metadata')
        self.assertEqual(callback_metadata_mask(PREFIX+old+b'\n',0),6)

    def test_metadata_diagnostic_reports_only_bounded_field_mask(self):
        mutations=(
            (CALLBACK.replace(b'suffix_visits=2',b'suffix_visits=257'),1),
            (CALLBACK.replace(b'visits=13',b'visits=14'),2),
            (CALLBACK.replace(b'writes=8',b'writes=9'),4),
            (CALLBACK.replace(b'visits=13 writes=8',b'visits=14 writes=9'),6),
            (CALLBACK+b' guest_pc=0x80000000',8),
        )
        for marker,mask in mutations:
            with self.subTest(mask=mask):
                raw=PREFIX+marker+b'\n'
                self.assertFalse(inspect(raw,0)[1])
                self.assertEqual(callback_metadata_mask(raw,0),mask)
                self.assertEqual(refusal_category(raw,0),'callback_metadata')
        self.assertEqual(callback_metadata_mask(SUCCESS,0),0)
        self.assertEqual(callback_metadata_mask(PREFIX,0),8)
        self.assertEqual(callback_metadata_mask(PREFIX+b'V1095_OTHER\n',0),8)
        self.assertEqual(callback_metadata_mask(PREFIX,0,True),0)
        for args in ((b'',0,'false'),('str',0,False),(b'',1.0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(input=str(args)[:40]),self.assertRaises(ValueError):
                callback_metadata_mask(*args)


    def test_original_suffix_count_matches_shared_1_through_256_contract(self):
        # Original owner run 46337283571 rejected only suffix_visits.
        from audit_v1101_postalarm import RESULT as shared_result
        native=(Path(__file__).with_name('wii_third_alarm_suffix_v1047.h')
                .read_text(encoding='utf-8'))
        self.assertIn('suffix_.start(c,rows,pc,256u,true)',native)
        for count in (1,2,3,6,11,17,128,255,256):
            with self.subTest(count=count):
                marker=CALLBACK.replace(
                    b'suffix_visits=2 ',f'suffix_visits={count} '.encode('ascii'))
                self.assertIsNotNone(re.fullmatch(shared_result,marker))
                self.assertTrue(callback_line_valid(marker))
                self.assertTrue(diagnostic(marker))
                self.assertTrue(inspect(PREFIX+marker+b'\n',0)[1])
                self.assertEqual(callback_metadata_mask(PREFIX+marker+b'\n',0),0)
        invalid=((b'0',1),(b'257',1),(b'999',1),(b'02',1),
                 (b'002',1),(b'000',1),(b'0001',8),(b'-1',8),
                 (b'2.0',8),(b'2 guest_pc=0x80000000',8))
        for value,mask in invalid:
            with self.subTest(invalid=value):
                marker=CALLBACK.replace(b'suffix_visits=2 ',b'suffix_visits='+value+b' ')
                self.assertNotEqual(marker,CALLBACK)
                self.assertFalse(callback_line_valid(marker))
                self.assertFalse(diagnostic(marker))
                self.assertFalse(inspect(PREFIX+marker+b'\n',0)[1])
                self.assertEqual(refusal_category(PREFIX+marker+b'\n',0),'callback_metadata')
                self.assertEqual(callback_metadata_mask(PREFIX+marker+b'\n',0),mask)
        self.assertFalse(callback_line_valid('not bytes'))


    def test_synthetic_original_label_collector_suffix_boundaries(self):
        # The independent collector audits actual synthetic instruction rows,
        # not just the textual V1095 regex. The sixth callsite is terminal.
        from collect_third_alarm_suffix_v1044 import collect_after_alarm
        root=0x80004000
        nop=0x60000000
        bctrl=0x4e800421
        def bl(pc,dest):
            return 0x48000001|((dest-pc)&0x03fffffc)
        first_five=[bl(root+4*i,root+0x1000) for i in range(5)]
        for count in (1,2,3,11,17,128,255,256):
            with self.subTest(suffix=count):
                words=first_five+[nop]*(count-1)+[bctrl]
                start=root+20
                rows=collect_after_alarm(root,words,words.copy(),set(),start)
                self.assertEqual(len(rows),count)
                terminal=root+4*(5+count-1)
                self.assertEqual(rows[terminal],(bctrl,6,2))
                self.assertEqual(rows[start][0],bctrl if count==1 else nop)
                marker=CALLBACK.replace(
                    b'suffix_visits=2 ',f'suffix_visits={len(rows)} '.encode('ascii'))
                self.assertTrue(inspect(PREFIX+marker+b'\n',0)[1])
                self.assertEqual(callback_metadata_mask(PREFIX+marker+b'\n',0),0)
                if count>1:
                    altered=words.copy()
                    altered[5]=0x60000001
                    with self.assertRaisesRegex(ValueError,'third alarm suffix word'):
                        collect_after_alarm(root,words,altered,set(),start)
        too_many=first_five+[nop]*256+[bctrl]
        with self.assertRaisesRegex(ValueError,'third alarm suffix geometry'):
            collect_after_alarm(root,too_many,too_many.copy(),set(),root+20)
        invalid=CALLBACK.replace(b'suffix_visits=2 ',b'suffix_visits=257 ')
        self.assertFalse(inspect(PREFIX+invalid+b'\n',0)[1])
        self.assertEqual(callback_metadata_mask(PREFIX+invalid+b'\n',0),1)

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
            (PREFIX+CALLBACK.replace(b'writes=8',b'writes=9')+b'\n',0,False,'callback_metadata'),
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
