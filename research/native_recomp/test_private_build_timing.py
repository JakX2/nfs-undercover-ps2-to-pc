#!/usr/bin/env python3
"""Original-free regressions for opt-in stage timing, including exceptions."""
import io
import os
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import private_build_timing as timing
import windows_full_build_v426 as driver


class PrivateBuildTiming(unittest.TestCase):
    def _invoke(self,stage,rc,expired,clock=(1000000000,2500000000)):
        with TemporaryDirectory() as td, \
             patch.dict(os.environ,{'UNDERCOVER_PRIVATE_BUILD_TIMING':'1'}), \
             patch.object(timing.time,'perf_counter_ns',side_effect=clock), \
             patch.object(driver,'command') as runner:
            def fake(_args,_log,_seconds,timeout_status=None,**kwargs):
                timeout_status['expired']=expired
                return rc
            runner.side_effect=fake
            output=io.StringIO()
            with redirect_stdout(output):
                if rc or expired:
                    with self.assertRaisesRegex(driver.BuildError,
                                               stage+('_timeout' if expired else '_failed')):
                        driver.run_stage(stage,['fake'],Path(td),20)
                else:
                    driver.run_stage(stage,['fake'],Path(td),20)
            return output.getvalue(),runner.call_count


    def test_all_74_original_observer_and_build_stages_have_fixed_labels(self):
        # The authenticated original V1420 build emitted 74 named stage
        # boundaries, plus the V1421 wireless installer and native launch.
        # The next owner run must measure all, not only its
        # compile/link stage: observer stages dominate total turnaround.
        critical=(
            'startup_observer','success_wireless_frontier_observer',
            'wireless_write_observer','wireless_wrapper_observer',
            'second_ack_observer','native_rfi_observer',
            'success_wireless_observer','native_build','translation',
        )
        self.assertTrue(set(critical).issubset(timing.TIMED_STAGES))
        self.assertEqual(len(timing.TIMED_STAGES), 83)
        with patch.dict(os.environ, {'UNDERCOVER_PRIVATE_BUILD_TIMING':'1'}):
            for name in critical:
                with self.subTest(stage=name):
                    self.assertIsInstance(timing.begin(name),int)
            for unsafe in ('0x80000000_observer',
                           'private_path_observer',
                           'guest_func_8000', 'x\\nowner_pc', 'fake_observer'):
                with self.subTest(unsafe=unsafe):
                    self.assertIsNone(timing.begin(unsafe))

    def test_successor_timing_labels_match_existing_builder(self):
        import inspect
        import re
        source=inspect.getsource(driver.build)
        successors={
            'success_suffix_observer','success_handler_return_observer',
            'success_rfi_observer','success_dispatch_observer',
            'success_ack_observer','success_ack_helper_observer',
            'success_ack_callback_observer',
        }
        actual=set(re.findall(r"run_stage\('([^']+)'",source))
        self.assertTrue(successors.issubset(actual))
        self.assertTrue(successors.issubset(timing.TIMED_STAGES))

    def test_selected_original_stages_emit_fixed_bounded_durations(self):
        for stage in timing.TIMED_STAGES - {'native_execution'}:
            with self.subTest(stage=stage):
                out,calls=self._invoke(stage,0,False)
                self.assertEqual(calls,1)
                self.assertIn(
                    f'V426_WINDOWS_DURATION stage={stage} elapsed_ms=1500 '
                    'outcome=passed boot_verified=0',out)
                self.assertIn(f'V426_WINDOWS_STAGE stage={stage} passed=1',out)
                self.assertNotIn(str(Path.cwd()),out)

    def test_failure_and_timeout_are_distinguished_from_exit_124(self):
        out,_=self._invoke('native_build',124,False)
        self.assertIn('outcome=failed boot_verified=0',out)
        self.assertIn('reason=failed',out)
        out,_=self._invoke('native_build',124,True)
        self.assertIn('outcome=timeout boot_verified=0',out)
        self.assertIn('reason=timeout',out)

    def test_exception_is_observed_but_preserved(self):
        with TemporaryDirectory() as td, \
             patch.dict(os.environ,{'UNDERCOVER_PRIVATE_BUILD_TIMING':'1'}), \
             patch.object(timing.time,'perf_counter_ns',side_effect=(0,3000000)), \
             patch.object(driver,'command',side_effect=OSError('private path')):
            stream=io.StringIO()
            with redirect_stdout(stream):
                with self.assertRaisesRegex(OSError,'private path'):
                    driver.run_stage('translation',['private'],Path(td),30)
            self.assertIn('stage=translation elapsed_ms=3 '
                          'outcome=exception boot_verified=0',stream.getvalue())
            self.assertNotIn('private path',stream.getvalue())

    def test_default_off_unknown_labels_and_wrong_flag_stay_silent(self):
        for value in (None,'0','true','2'):
            with self.subTest(value=value), \
                 patch.dict(os.environ,{'UNDERCOVER_PRIVATE_BUILD_TIMING':value or '0'}):
                self.assertIsNone(timing.begin('translation'))
        with patch.dict(os.environ,{'UNDERCOVER_PRIVATE_BUILD_TIMING':'1'}):
            for bad in ('guest_pc_80000000','private-output\\nLEAK','',None,5):
                self.assertIsNone(timing.begin(bad))
            self.assertIsNotNone(timing.begin('native_execution'))
        with TemporaryDirectory() as td, \
             patch.dict(os.environ,{'UNDERCOVER_PRIVATE_BUILD_TIMING':'0'}), \
             patch.object(driver,'command') as runner:
            def fake(_args,_log,_seconds,timeout_status=None,**kwargs):
                timeout_status['expired']=False
                return 0
            runner.side_effect=fake
            output=io.StringIO()
            with redirect_stdout(output):
                driver.run_stage('translation',['fake'],Path(td),5)
            self.assertNotIn('V426_WINDOWS_DURATION',output.getvalue())

    def test_opt_out_keeps_legacy_success_contract_even_with_minimal_mock(self):
        # Before timing existed, a mocked successful command() could leave
        # its optional timeout witness empty. Do not introduce a new status
        # lookup or runtime requirement when the telemetry opt-in is off.
        with TemporaryDirectory() as td, \
             patch.dict(os.environ, {'UNDERCOVER_PRIVATE_BUILD_TIMING':'0'}), \
             patch.object(driver,'command', return_value=0):
            output=io.StringIO()
            with redirect_stdout(output):
                driver.run_stage('translation',['fake'],Path(td),5)
            self.assertIn('V426_WINDOWS_STAGE stage=translation passed=1',
                          output.getvalue())
            self.assertNotIn('V426_WINDOWS_DURATION',output.getvalue())

    def test_time_clamps_and_validation(self):
        with patch.object(timing.time,'perf_counter_ns',return_value=2**63):
            out=io.StringIO()
            with redirect_stdout(out):
                timing.finish('native_execution',0,'passed')
            self.assertIn('elapsed_ms=9000000',out.getvalue())
        with patch.object(timing.time,'perf_counter_ns',return_value=1):
            out=io.StringIO()
            with redirect_stdout(out):
                timing.finish('native_execution',100,'failed')
            self.assertIn('elapsed_ms=0',out.getvalue())
        for rc,timeout in ((124,False),(124,True),(0,False)):
            self.assertEqual(timing.outcome(rc,timeout),
                             'timeout' if timeout else ('passed' if rc==0 else 'failed'))
        for rc,timeout in ((124,0),('124',False)):
            with self.assertRaisesRegex(ValueError,'private_timing_status'):
                timing.outcome(rc,timeout)
        for stage,started,status in (
            ('private_pc',0,'passed'),('translation',0,'owner_pc'),
            ('translation','0','passed'),
        ):
            with self.assertRaisesRegex(ValueError,'private_timing_contract'):
                timing.finish(stage,started,status)

    def test_existing_launcher_has_identical_command_arguments(self):
        from inspect import getsource
        source=getsource(driver.build)
        self.assertIn("rc=command([exe,dol,config],launch/'private.log',20",source)
        self.assertIn("launch_timer=private_timing_begin('native_execution')",source)
        self.assertIn("private_timing_finish('native_execution',launch_timer,",source)
        self.assertIn("run_stage('native_build',['cmake','--build',out",source)


if __name__=='__main__':
    unittest.main()
