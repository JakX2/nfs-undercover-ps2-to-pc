#!/usr/bin/env python3
"""Original-free Windows V1403 same-process OS-time callback witness mutations."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_success_time_v1403 import inspect,diagnostic,TIME,refusal_category,time_metadata_mask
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


    def test_refusal_reasons_and_exact_count_mismatch_bits(self):
        # No raw guest fields or private addresses may appear in public results.
        corruptions=(
            (b'leaves=3',b'leaves=4',1),
            (b'system_visits=25',b'system_visits=24',2),
            (b'leaf_visits=18',b'leaf_visits=17',4),
            (b'polls=1',b'polls=2',8),
            (b'reads=3',b'reads=4',16),
            (b'original_return=1',b'original_return=0',32),
        )
        for before,after,mask in corruptions:
            with self.subTest(field=before):
                self.assertIn(before,TIME)
                altered=TIME.replace(before,after)
                self.assertNotEqual(TIME,altered)
                raw=PREFIX+altered+b'\n'
                self.assertFalse(inspect(raw,0)[1])
                self.assertEqual(refusal_category(raw,0),'time_metadata')
                self.assertEqual(time_metadata_mask(raw,0),mask)
        self.assertEqual(time_metadata_mask(SUCCESS,0),0)
        self.assertEqual(time_metadata_mask(PREFIX,0),32)
        self.assertEqual(time_metadata_mask(PREFIX,0,True),0)
        fault=b'V1103_POSTALARM_TIME_FAULT route=7 witness=2 stage=3'
        cases=(
            (PREFIX,0,False,'time_absent'),
            (PREFIX+fault+b'\n',126,False,'time_fault'),
            (SUCCESS+b'EXTRA\n',0,False,'time_extra'),
            (PREFIX+b'[CALL] malformed\n',0,False,'trace_tail'),
            (PREFIX+b'BAD\n',0,False,'other_tail'),
            (PREFIX,0,True,'timeout'),
            (PREFIX,126,False,'nonzero_exit'),
            (SUCCESS.replace(b'changed=0',b'changed=1'),0,False,'callback_prefix'),
            (TIME+b'\n'+PREFIX,0,False,'early_time'),
            (TIME+b'\n',0,False,'callback_cardinality'),
        )
        for raw,rc,expired,reason in cases:
            with self.subTest(reason=reason):
                self.assertEqual(refusal_category(raw,rc,expired),reason)
                self.assertNotIn('0x',reason)
        for args in ((b'',0,'false'),('str',0,False),(b'',1.0,False),
                     (b'',0,0),(b'x'*(MAX_LOG+1),0,False)):
            with self.subTest(input=str(args)[:40]):
                with self.assertRaises(ValueError):
                    refusal_category(*args)
                with self.assertRaises(ValueError):
                    time_metadata_mask(*args)

    def test_witness_and_build_diagnostics_are_original_free(self):
        from pathlib import Path
        import inspect as introspect
        from audit_v1107_postalarm_time import RESULT
        from windows_full_build_v426 import build
        self.assertEqual(TIME,RESULT)
        witness=(Path(__file__).with_name('wii_callback_time_v810.h')
                 .read_text(encoding='utf-8'))
        native=(Path(__file__).with_name('wii_second_ack_live_v958.h')
                .read_text(encoding='utf-8'))
        host=introspect.getsource(build)
        for token in ('time_visits_!=25u','cursor_!=3u','++leaf_visits_',
                      '++polls_','++reads_'):
            self.assertIn(token,witness)
        for token in ('V1103_POSTALARM_TIME_RETURN original_return=1',
                      't.cursor()','t.time_visits()','t.leaf_visits()',
                      't.polls()','t.reads()'):
            self.assertIn(token,native)
        for token in ('if owner_native_success_time and not ok:',
                      'V1403_WINDOWS_TIME_DIAG reason=',
                      'V1403_WINDOWS_TIME_FIELDS mismatch_mask=',
                      "reason=='time_metadata'"):
            self.assertIn(token,host)
        self.assertLess(host.index("row,ok=inspect_success_time(raw,rc"),
                        host.index('if owner_native_success_time and not ok:'))

    def test_predecessor_count_mutation_cannot_be_a_noop(self):
        self.assertIn(b'writes=8',CALLBACK)
        self.assertNotEqual(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=9'))


    def test_variable_original_callback_suffix_survives_all_later_audits(self):
        # A downstream fixed-string lookup must never discard valid V1402 proof.
        from test_windows_success_dispatch_v1450 import SUCCESS as FINAL
        from windows_success_dispatch_v1450 import inspect as inspect_dispatch
        from windows_success_callback_v1402 import inspect as inspect_callback
        for count in (1,3,11,17,256):
            with self.subTest(suffix=count):
                alternate=CALLBACK.replace(
                    b'suffix_visits=2 ',f'suffix_visits={count} '.encode('ascii'))
                self.assertNotEqual(alternate,CALLBACK)
                current=SUCCESS.replace(CALLBACK,alternate)
                latest=FINAL.replace(CALLBACK,alternate)
                self.assertTrue(inspect_callback(
                    current.split(TIME+b'\n')[0],0)[1])
                self.assertTrue(inspect(current,0)[1])
                self.assertTrue(inspect_dispatch(latest,0)[1])
                self.assertEqual(time_metadata_mask(current,0),0)
                # The range must not admit a modified fixed callback field.
                altered=current.replace(b'writes=8',b'writes=9')
                self.assertFalse(inspect(altered,0)[1])
                self.assertEqual(refusal_category(altered,0),'callback_cardinality')
                self.assertFalse(inspect_dispatch(
                    latest.replace(b'writes=8',b'writes=9'),0)[1])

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
