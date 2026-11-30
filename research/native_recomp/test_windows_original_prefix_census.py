#!/usr/bin/env python3
"""Original-free longest Windows guest-prefix audit regression."""
import unittest
from windows_startup_scope_v434 import MAX_LOG
from windows_original_prefix_census import STAGES,longest,summary
from test_windows_success_ack_callback_v1462 import SUCCESS,PATH,CALLBACK as ACK_CALLBACK
from windows_success_callback_v1402 import CALLBACK
from windows_success_alarm_v1401 import ALARM

class OriginalPrefixCensus(unittest.TestCase):

    def test_two_independent_callback_predicates_are_not_shadowed(self):
        from windows_success_callback_v1402 import (
            CALLBACK as V1095, callback_line_valid as old_callback,
        )
        from windows_success_ack_callback_v1462 import (
            CALLBACK as V1180, callback_line_valid as new_callback,
        )
        self.assertIs(STAGES[2][1],old_callback)
        self.assertIs(STAGES[-1][1],new_callback)
        self.assertTrue(old_callback(V1095))
        self.assertFalse(old_callback(V1180))
        self.assertTrue(new_callback(V1180))
        self.assertFalse(new_callback(V1095))

    def test_exact_chain_preserves_each_stage(self):
        rows=SUCCESS.splitlines()
        self.assertEqual(len(STAGES),13)
        previous=-1
        for stage,marker,_ in STAGES:
            matches=[i for i,line in enumerate(rows)
                     if (line==marker if type(marker) is bytes else marker(line))]
            with self.subTest(stage=stage):
                self.assertEqual(len(matches),1)
                i=matches[0]
                self.assertGreater(i,previous)
                previous=i
                prefix=b'\n'.join(rows[:i+1])+b'\n'
                self.assertEqual(longest(prefix),(stage,i))
                self.assertIn(f'stage={stage} authenticated=1',summary(prefix,0))
                self.assertIn('terminal_clean=1 boot_verified=0',summary(prefix,0))
                self.assertIn('terminal_clean=0 boot_verified=0',
                              summary(prefix+b'UNVERIFIED_TAIL\n',126))
        self.assertEqual(longest(SUCCESS),('v1462',len(rows)-1))

    def test_original_suffix_variants_are_not_ignored_downstream(self):
        for visits in (1,3,11,17,256):
            with self.subTest(visits=visits):
                marker=CALLBACK.replace(b'suffix_visits=2 ',
                    f'suffix_visits={visits} '.encode('ascii'))
                raw=SUCCESS.replace(CALLBACK,marker)
                self.assertNotEqual(raw,SUCCESS)
                self.assertEqual(longest(raw)[0],'v1462')
                self.assertIn('terminal_clean=1',summary(raw,0))


    def test_v1180_original_nested_path_bounds_are_not_synthetic_equivalence(self):
        for count in (1,11,71,128,255,256):
            with self.subTest(count=count):
                marker=PATH.replace(b'visits=71 ',
                    f'visits={count} '.encode('ascii'))
                raw=SUCCESS.replace(ACK_CALLBACK,marker)
                self.assertEqual(longest(raw)[0],'v1462')
                self.assertIn('terminal_clean=1 boot_verified=0',summary(raw,0))
        for count in (0,257):
            marker=PATH.replace(b'visits=71 ',
                f'visits={count} '.encode('ascii'))
            self.assertEqual(longest(SUCCESS.replace(ACK_CALLBACK,marker))[0],'v1461')

    def test_damaged_and_out_of_order_records_cannot_advance(self):
        bad_callback=SUCCESS.replace(CALLBACK,CALLBACK.replace(b'writes=8',b'writes=9'))
        self.assertEqual(longest(bad_callback)[0],'v1401')
        bad_early=SUCCESS.replace(ALARM,b'V1095_EARLY\n'+ALARM)
        self.assertEqual(longest(bad_early)[0],'v1400')
        after_callback=SUCCESS.replace(CALLBACK,CALLBACK+b'\n'+CALLBACK)
        self.assertEqual(longest(after_callback)[0],'v1401')
        unexpected=SUCCESS.replace(CALLBACK,CALLBACK+b'\nUNKNOWN')
        self.assertEqual(longest(unexpected)[0],'v1402')
        invalid_order=SUCCESS.replace(CALLBACK,b'V1103_EARLY\n'+CALLBACK)
        self.assertEqual(longest(invalid_order)[0],'v1401')
        tampered_prefix=SUCCESS.replace(b'changed=0',b'changed=1')
        self.assertEqual(longest(tampered_prefix)[0],'none')
        self.assertEqual(longest(b''),('none',-1))
        self.assertIn('stage=none authenticated=0',summary(b'',0))

    def test_actual_exit_is_independent_of_prior_guest_witness(self):
        for rc,timed_out,reason in (
            (0,False,'zero'),(126,False,'other'),
            (-1,False,'exception'),(0xc0000005,False,'exception'),
            (0,True,'timeout'),
        ):
            with self.subTest(rc=rc,timed_out=timed_out):
                result=summary(SUCCESS,rc,timed_out)
                self.assertIn('stage=v1462 authenticated=1',result)
                self.assertIn('process_exit='+reason,result)
                self.assertIn('terminal_clean='+str(int(rc==0 and not timed_out)),result)
                self.assertTrue(result.endswith('boot_verified=0'))

    def test_does_not_inspect_private_data_or_accept_wrong_types(self):
        import inspect as introspect
        from windows_full_build_v426 import build
        source=introspect.getsource(build)
        self.assertIn('windows_original_prefix_census.summary(',source)
        self.assertIn('if owner_native_success_dispatch:',source)
        self.assertLess(source.index('row,ok=inspect_success_dispatch(raw,rc'),
                        source.index('windows_original_prefix_census.summary('))
        for args in ((b'x'*(MAX_LOG+1),0,False),('text',0,False),
                     (b'',1.0,False),(b'',0,'false'),(b'',0,0)):
            with self.subTest(kind=type(args[0]).__name__):
                with self.assertRaises(ValueError):
                    summary(*args)
        with self.assertRaises(ValueError):
            longest('not bytes')

if __name__=='__main__':
    unittest.main()
