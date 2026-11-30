#!/usr/bin/env python3
"""Synthetic immutable-executable trace-off / filtered / unfiltered tests."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from same_image_trace_only_control import (
    compare_trace_output,public_summary,MODES,QUIET_SENTINEL,
)
from test_same_image_flag_compare import input_files,env,private_report

CALL=(b'[CALL] 0x8000403C lr=0x8000401C '
      b'r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 '
      b'r13=0x0 r1=0x80000000\n')


class ThreeTraceModes(unittest.TestCase):
    def test_same_executable_three_isolated_env_modes_and_private_reports(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            exe,dol,config=input_files(root)
            starts=[]
            def run(args,log,seconds,*,env,cwd,timeout_status):
                mode=('off' if env['NWII_TRACE_CALLS']=='0' else
                      'quiet' if env.get('NWII_TRACE_ONLY')==QUIET_SENTINEL
                      else 'full')
                starts.append((mode,args[:],seconds,env.copy(),cwd))
                log.write_bytes(b'owner-private synthetic\n'+
                                (CALL if mode=='full' else b''))
                private_report(cwd,'0' if mode=='off' else '1')
                timeout_status['expired']=False
                return 126
            result=compare_trace_output(
                exe,dol,config,root/'private-trial',env(),runner=run)
            self.assertEqual([x[0] for x in starts],list(MODES))
            self.assertTrue(result.comparable)
            self.assertTrue(result.quiet_no_calls)
            self.assertTrue(result.full_calls_seen)
            self.assertEqual([x[1][0] for x in starts],[exe]*3)
            self.assertEqual([x[1][1] for x in starts],[dol]*3)
            self.assertEqual({x[2] for x in starts},{20})
            for mode,args,_,flags,cwd in starts:
                self.assertEqual(args[2].read_bytes(),config.read_bytes())
                self.assertEqual(flags['NWII_TRACE'],'1')
                self.assertEqual(flags['NWII_TRACE_OUT'],str(cwd))
                self.assertEqual(flags['HOME'],str(cwd))
                self.assertEqual(flags['USERPROFILE'],str(cwd))
                self.assertEqual(flags['NWII_TRACE_CALLS'],
                                 '0' if mode=='off' else '1')
                self.assertEqual(flags.get('NWII_TRACE_ONLY'),
                                 QUIET_SENTINEL if mode=='quiet' else None)
                self.assertEqual(flags['EXTRA'],'unchanged')
            summary=public_summary(result)
            self.assertEqual(len(summary),4)
            self.assertIn('quiet_no_calls=1 full_calls_seen=1',summary[0])
            self.assertIn('causal_proof=0 boot_verified=0',summary[0])
            for line in summary:
                self.assertNotIn('0x8000403C',line)
                self.assertNotIn(str(dol),line)
                self.assertNotIn(str(exe),line)

    def test_silent_condition_with_unfiltered_call_fails_comparability(self):
        with TemporaryDirectory() as td:
            root=Path(td);exe,dol,config=input_files(root)
            def run(args,log,seconds,*,env,cwd,timeout_status):
                log.write_bytes(CALL)
                private_report(cwd,'1')
                timeout_status['expired']=False
                return 0
            result=compare_trace_output(
                exe,dol,config,root/'private',env(),runner=run)
            self.assertFalse(result.comparable)
            self.assertFalse(result.quiet_no_calls)

    def test_no_full_call_cannot_prove_filtered_trace_is_working(self):
        with TemporaryDirectory() as td:
            root=Path(td);exe,dol,config=input_files(root)
            def run(args,log,seconds,*,env,cwd,timeout_status):
                log.write_bytes(b'')
                private_report(cwd,'1')
                timeout_status['expired']=False
                return 126
            result=compare_trace_output(
                exe,dol,config,root/'private',env(),runner=run)
            self.assertFalse(result.comparable)
            self.assertFalse(result.full_calls_seen)

    def test_rejects_timeout_modified_image_and_preexisting_scratch(self):
        with TemporaryDirectory() as td:
            root=Path(td);exe,dol,config=input_files(root)
            calls=[]
            def run(args,log,seconds,*,env,cwd,timeout_status):
                calls.append(env['NWII_TRACE_CALLS'])
                exe.write_bytes(b'corrupted')
                log.write_bytes(b'')
                private_report(cwd,'1')
                timeout_status['expired']=False
                return 126
            with self.assertRaisesRegex(ValueError,'private_input_modified'):
                compare_trace_output(exe,dol,config,root/'private',env(),
                                     runner=run)
            self.assertEqual(calls,['0'])
        with TemporaryDirectory() as td:
            root=Path(td);exe,dol,config=input_files(root)
            flags=env();flags['NWII_TRACE_ONLY']=QUIET_SENTINEL
            with self.assertRaisesRegex(ValueError,'private_trace_environment'):
                compare_trace_output(exe,dol,config,root/'private',flags)
            self.assertFalse((root/'private').exists())
            (root/'private').mkdir()
            with self.assertRaisesRegex(ValueError,'private_scratch_exists'):
                compare_trace_output(exe,dol,config,root/'private',env())

    def test_timeout_and_missing_native_scope_remain_inconclusive(self):
        with TemporaryDirectory() as td:
            root=Path(td);exe,dol,config=input_files(root)
            def run(args,log,seconds,*,env,cwd,timeout_status):
                mode=env['NWII_TRACE_CALLS']
                log.write_bytes(CALL if env.get('NWII_TRACE_ONLY') is None
                                and mode=='1' else b'')
                if mode=='1':
                    private_report(cwd,'1')
                timeout_status['expired']=(mode=='0')
                return 124
            result=compare_trace_output(
                exe,dol,config,root/'private',env(),runner=run)
            self.assertFalse(result.comparable)
            self.assertEqual(result.trials[0].exit_class,'timeout')
            self.assertEqual(result.trials[2].exit_class,'nonzero')


if __name__=='__main__':
    unittest.main()
