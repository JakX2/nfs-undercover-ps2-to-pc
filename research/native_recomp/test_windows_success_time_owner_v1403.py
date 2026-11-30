#!/usr/bin/env python3
"""Original-free Windows V1403 owner OS-time mode integration contracts."""
import inspect
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory

from windows_full_build_v426 import (build,callback_activation_contract,BuildError,
                                    trace_v1402_callback_control)
import windows_success_time_full_build_v1403 as owner
import windows_success_time_v1403 as audit

HERE=Path(__file__).resolve().parent


class WindowsTimeOwner(unittest.TestCase):
    def test_explicit_default_off_owner_scope_and_predecessors(self):
        src=inspect.getsource(build)
        for marker in (
            'owner_native_success_time=False',
            "raise BuildError('success_time_scope')",
            'not owner_native_success_callback',
            "run_stage('success_time_observer',",
            'prepare_windows_success_time_v1403.py',
            "env['UNDERCOVER_V1103_POSTALARM_TIME']='1'",
            "row,ok=inspect_success_time(raw,rc",
            'from windows_success_time_v1403 import diagnostic as handler_time_diagnostic',
            "run_stage('success_callback_observer',",
            "run_stage('success_alarm_observer',",
            "run_stage('success_third_observer',",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)
        self.assertFalse(audit.inspect(b'',0)[1])

    def test_time_extension_requires_private_macro_and_host_launch_flag(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            directory=root/'nWiiRuntime/include/undercover'
            directory.mkdir(parents=True)
            file=directory/'v958_private_second_ack.h'
            predecessors=(
                '#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n',
                '#define UNDERCOVER_V1049_PRIVATE_ABI_PROVEN 1\n',
                '#define UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD 1\n',
                '#define UNDERCOVER_V1048_PRIVATE_THIRD_ALARM 1\n',
                '#define UNDERCOVER_V1095_PRIVATE_AFTER_ALARM 1\n',
            )
            time_macro='#define UNDERCOVER_V1103_PRIVATE_POSTALARM_TIME 1\n'
            flags=dict.fromkeys((
                'UNDERCOVER_V1028_THIRD_TRANSFER',
                'UNDERCOVER_V1400_SUCCESS_THIRD',
                'UNDERCOVER_V1048_THIRD_ALARM',
                'UNDERCOVER_V1095_AFTER_ALARM',
            ),'1')
            file.write_text('#pragma once\n'+''.join(predecessors),encoding='utf-8')
            callback_activation_contract(root,flags)
            with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                callback_activation_contract(root,flags,include_time=True)
            file.write_text('#pragma once\n'+''.join(predecessors)+time_macro,encoding='utf-8')
            callback_activation_contract(root,include_time=True)
            callback_activation_contract(root,flags)
            with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                callback_activation_contract(root,flags,include_time=True)
            time_flags=flags|{'UNDERCOVER_V1103_POSTALARM_TIME':'1'}
            callback_activation_contract(root,time_flags,include_time=True)
            for bad in ('0','true','',None):
                altered=time_flags.copy()
                if bad is None:
                    altered.pop('UNDERCOVER_V1103_POSTALARM_TIME')
                else:
                    altered['UNDERCOVER_V1103_POSTALARM_TIME']=bad
                with self.subTest(bad=bad),self.assertRaisesRegex(
                        BuildError,'success_callback_activation'):
                    callback_activation_contract(root,altered,include_time=True)
            file.write_text('#pragma once\n'+''.join(predecessors)+time_macro*2,encoding='utf-8')
            with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                callback_activation_contract(root,time_flags,include_time=True)
            with self.assertRaisesRegex(BuildError,'success_callback_activation'):
                callback_activation_contract(root,time_flags,include_time=1)

    def test_time_activation_is_checked_before_link_and_launch(self):
        source=inspect.getsource(build)
        self.assertIn('callback_activation_contract(generated,include_time=owner_native_success_time)',source)
        self.assertIn('callback_activation_contract(generated,env,include_time=owner_native_success_time)',source)
        self.assertLess(source.index('callback_activation_contract(generated,include_time=owner_native_success_time)'),
                        source.index("run_stage('native_config'"))
        self.assertLess(source.index('callback_activation_contract(generated,env,include_time=owner_native_success_time)'),
                        source.index("rc=command([exe,dol,config]"))

    def test_v1403_native_compile_flag_and_private_time_guard(self):
        src=inspect.getsource(build)
        self.assertIn(' /DUNDERCOVER_V1402_EXPECT_CALLBACK=1',src)
        self.assertIn(' /DUNDERCOVER_V1403_EXPECT_TIME=1',src)
        self.assertIn("if owner_native_success_callback else ''",src)
        self.assertIn("if owner_native_success_time else ''",src)
        self.assertLess(src.index(" /DUNDERCOVER_V1402_EXPECT_CALLBACK=1"),
                        src.index(" /DUNDERCOVER_V1403_EXPECT_TIME=1"))
        runtime=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        guard='#if defined(UNDERCOVER_V1403_EXPECT_TIME) && '
        self.assertEqual(runtime.count(guard),1)
        self.assertIn('!defined(UNDERCOVER_V1402_EXPECT_CALLBACK)',runtime)
        self.assertIn('!defined(UNDERCOVER_V1103_PRIVATE_POSTALARM_TIME)',runtime)
        self.assertIn('#error "Original V1403 OS-time compile activation missing"',runtime)
        self.assertLess(runtime.index(guard),
                        runtime.index('#ifdef UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE'))
        self.assertLess(runtime.index('#include "v958_private_second_ack.h"'),
                        runtime.index(guard))

    def test_wrapper_requires_entire_same_process_owner_chain(self):
        src=inspect.getsource(owner.main)
        for marker in (
            'owner_native_success_time=True',
            'owner_native_success_callback=True',
            'owner_native_success_alarm=True',
            'owner_native_success_third=True',
            'owner_native_transfer_abi=True',
            'owner_native_success_frontier=True',
            'owner_native_shared_post_ack=True',
            "scope='os-si-handler-time'",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,src)
        self.assertNotIn('--successful-response',src)


    def test_same_image_callback_control_does_not_change_original_flags(self):
        # Actual callback evidence comes only from the strict V1402 auditor.
        # All samples here are original-free synthetic log fixtures.
        from test_windows_success_callback_v1402 import SUCCESS
        flags={
            'NWII_TRACE':'1', 'NWII_TRACE_CALLS':'0',
            'UNDERCOVER_V1103_POSTALARM_TIME':'1',
            'UNDERCOVER_V1095_AFTER_ALARM':'1',
            'UNDERCOVER_V1048_THIRD_ALARM':'1',
            'UNDERCOVER_V1400_SUCCESS_THIRD':'1',
            'UNRELATED_FLAG':'keep',
        }
        for body,rc,expired,expected in (
            (SUCCESS,0,False,'verified=1 reason=matched'),
            (SUCCESS,126,False,'verified=0 reason=nonzero_exit'),
            (SUCCESS+b'GUEST_SUFFIX\n',0,False,'verified=0 reason=callback_extra'),
            (b'',0,False,'verified=0 reason=alarm_cardinality'),
            (SUCCESS,0,True,'verified=0 reason=timeout'),
        ):
            with self.subTest(expected=expected),TemporaryDirectory() as td:
                root=Path(td);launch=root/'launch';launch.mkdir()
                exe=root/'owner.exe';dol=root/'private.dol';config=launch/'config.toml'
                observed=[]
                def fake_run(args,log,deadline,*,env,cwd,timeout_status):
                    observed.append((args,log,deadline,dict(env),cwd))
                    log.write_bytes(body)
                    timeout_status['expired']=expired
                    return rc
                before=flags.copy()
                from contextlib import redirect_stdout
                from io import StringIO
                public=StringIO()
                with redirect_stdout(public):
                    result=trace_v1402_callback_control(
                        exe,dol,config,launch,flags,run=fake_run)
                self.assertIn(expected,result)
                self.assertIn('same_image=1 trace=1 time_disabled=1 ',result)
                self.assertIn('boot_verified=0',result)
                self.assertEqual(flags,before)
                self.assertEqual(len(observed),1)
                args,log,seconds,submitted,cwd=observed[0]
                self.assertEqual(args,[exe,dol,config])
                self.assertEqual(log,cwd/'private.log')
                self.assertEqual(seconds,20)
                self.assertEqual(cwd,launch/'v1402-control')
                self.assertNotIn('UNDERCOVER_V1103_POSTALARM_TIME',submitted)
                for key in ('UNDERCOVER_V1095_AFTER_ALARM',
                            'UNDERCOVER_V1048_THIRD_ALARM',
                            'UNDERCOVER_V1400_SUCCESS_THIRD','UNRELATED_FLAG'):
                    self.assertEqual(submitted[key],flags[key])
                self.assertEqual(submitted['NWII_TRACE'],'1')
                self.assertEqual(submitted['NWII_TRACE_CALLS'],'0')
                self.assertEqual(submitted['NWII_TRACE_OUT'],str(cwd))
                self.assertIn('V1403_CONTROL_NATIVE_SCOPE_TRACE status=absent',public.getvalue())
                self.assertNotIn('private.dol',public.getvalue())
                self.assertNotIn('0x8000',public.getvalue())


    def test_same_image_untraced_callback_control_is_independent(self):
        # This control isolates whether an opted-in native C++ scope trace
        # perturbs the original guest execution before the V1402 callback.
        from test_windows_success_callback_v1402 import SUCCESS
        flags={
            'NWII_TRACE':'1', 'NWII_TRACE_CALLS':'0',
            'UNDERCOVER_V1103_POSTALARM_TIME':'1',
            'UNDERCOVER_V1095_AFTER_ALARM':'1',
            'UNDERCOVER_V1048_THIRD_ALARM':'1',
            'UNDERCOVER_V1400_SUCCESS_THIRD':'1',
        }
        with TemporaryDirectory() as td:
            root=Path(td);launch=root/'launch';launch.mkdir()
            exe=root/'owner.exe';dol=root/'private.dol';config=launch/'config.toml'
            observed=[]
            def fake_run(args,log,deadline,*,env,cwd,timeout_status):
                observed.append((args,dict(env),cwd))
                log.write_bytes(SUCCESS)
                timeout_status['expired']=False
                return 0
            from io import StringIO
            from contextlib import redirect_stdout
            buf=StringIO()
            before=flags.copy()
            with redirect_stdout(buf):
                first=trace_v1402_callback_control(
                    exe,dol,config,launch,flags,run=fake_run)
                second=trace_v1402_callback_control(
                    exe,dol,config,launch,flags,run=fake_run,
                    trace_enabled=False)
            self.assertEqual(flags,before)
            self.assertIn('trace=1 time_disabled=1 verified=1 reason=matched',first)
            self.assertIn('trace=0 time_disabled=1 verified=1 reason=matched',second)
            self.assertEqual(len(observed),2)
            for args,env,cwd in observed:
                self.assertEqual(args,[exe,dol,config])
                self.assertNotIn('UNDERCOVER_V1103_POSTALARM_TIME',env)
                self.assertEqual(env['NWII_TRACE_OUT'],str(cwd))
                self.assertEqual(env['NWII_TRACE_CALLS'],'0')
                self.assertEqual(env['UNDERCOVER_V1400_SUCCESS_THIRD'],'1')
            self.assertEqual(observed[0][1]['NWII_TRACE'],'1')
            self.assertEqual(observed[1][1]['NWII_TRACE'],'0')
            self.assertEqual(observed[0][2],launch/'v1402-control')
            self.assertEqual(observed[1][2],launch/'v1402-control-untraced')
            self.assertIn('V1403_CONTROL_NATIVE_SCOPE_TRACE status=absent',buf.getvalue())
            self.assertNotIn('private.dol',buf.getvalue())
            self.assertNotIn('0x8000',buf.getvalue())
            for wrong in ('yes',0,None):
                with self.subTest(wrong=wrong),self.assertRaisesRegex(
                        BuildError,'v1403_control_activation'):
                    trace_v1402_callback_control(
                        exe,dol,config,launch,flags,run=fake_run,
                        trace_enabled=wrong)


    def test_matched_original_v1402_debug_call_logging_control(self):
        # The authenticated V1402 owner configured [CALL] logging but the
        # failed V1403 native-scope runs did not. Compare exact launch flags.
        old=(HERE.parents[1]/'.github/workflows/wii-v1402-windows-callback-owner.yml')
        self.assertIn("UNDERCOVER_NATIVE_TRACE_SUMMARY: '1'",
                      old.read_text(encoding='utf-8'))
        from windows_full_build_v426 import native_call_trace_launch_flag
        from unittest.mock import patch
        with patch.dict('os.environ',{'UNDERCOVER_NATIVE_TRACE_SUMMARY':'1'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'1')
        from test_windows_success_callback_v1402 import SUCCESS
        flags={
            'NWII_TRACE':'1', 'NWII_TRACE_CALLS':'0',
            'UNDERCOVER_V1103_POSTALARM_TIME':'1',
            'UNDERCOVER_V1095_AFTER_ALARM':'1',
            'UNDERCOVER_V1048_THIRD_ALARM':'1',
            'UNDERCOVER_V1400_SUCCESS_THIRD':'1',
        }
        prefix=b'[CALL] 0x80004000 lr=0x80004004\n'
        cases=(
            (prefix+SUCCESS,'verified=1 reason=matched'),
            (prefix+SUCCESS+b'BAD\n','verified=0 reason=callback_extra'),
            (prefix+SUCCESS+prefix,'verified=0 reason=callback_extra'),
            (prefix+b'no success\n','verified=0 reason=alarm_cardinality'),
        )
        for raw,expected in cases:
            with self.subTest(expected=expected),TemporaryDirectory() as td:
                root=Path(td);launch=root/'launch';launch.mkdir()
                original=flags.copy()
                outputs=[]
                def fake_run(args,log,deadline,*,env,cwd,timeout_status):
                    outputs.append((args,dict(env),cwd))
                    log.write_bytes(raw)
                    timeout_status['expired']=False
                    return 0
                from io import StringIO
                from contextlib import redirect_stdout
                public=StringIO()
                with redirect_stdout(public):
                    result=trace_v1402_callback_control(
                        root/'owner.exe',root/'private.dol',
                        root/'config.toml',launch,flags,
                        run=fake_run,trace_enabled=False,call_debug=True)
                self.assertIn(expected,result)
                self.assertIn('trace=0 time_disabled=1 ',result)
                self.assertIn('calls=1 boot_verified=0',result)
                self.assertEqual(original,flags)
                self.assertEqual(len(outputs),1)
                args,env,cwd=outputs[0]
                self.assertEqual(env['NWII_TRACE'],'0')
                self.assertEqual(env['NWII_TRACE_CALLS'],'1')
                self.assertNotIn('UNDERCOVER_V1103_POSTALARM_TIME',env)
                self.assertEqual(cwd,launch/'v1402-control-debug-calls')
                self.assertEqual(env['NWII_TRACE_OUT'],str(cwd))
                self.assertNotIn('0x8000',result+public.getvalue())
                self.assertNotIn('private.dol',result+public.getvalue())
                self.assertIn('V1403_CONTROL_NATIVE_SCOPE_TRACE status=absent',
                              public.getvalue())
                with self.assertRaisesRegex(BuildError,'v1403_control_replay'):
                    trace_v1402_callback_control(
                        root/'owner.exe',root/'private.dol',
                        root/'config.toml',launch,flags,
                        run=fake_run,trace_enabled=False,call_debug=True)
        with TemporaryDirectory() as td:
            root=Path(td);launch=root/'launch';launch.mkdir()
            for bad in (None,1,'true'):
                with self.subTest(bad=bad),self.assertRaisesRegex(
                        BuildError,'v1403_control_activation'):
                    trace_v1402_callback_control(
                        root/'owner.exe',root/'private.dol',
                        root/'config.toml',launch,flags,
                        run=lambda *args,**kwargs:None,
                        trace_enabled=False,call_debug=bad)
            with self.assertRaisesRegex(BuildError,'v1403_control_activation'):
                trace_v1402_callback_control(
                    root/'owner.exe',root/'private.dol',
                    root/'config.toml',launch,flags,
                    run=lambda *args,**kwargs:None,
                    trace_enabled=True,call_debug=True)
            self.assertFalse(any(launch.iterdir()))

    def test_debug_call_control_distinguishes_raw_from_filtered_witness(self):
        # Original-free audit-only comparison on one immutable synthetic log.
        # A trace row inserted between the V1400 and V1401 terminals is
        # rejected raw but may be dropped by the canonical call-log filter.
        # It is critical not to mistake that removal for a guest path change.
        from test_windows_success_callback_v1402 import SUCCESS
        from windows_success_alarm_v1401 import HANDOFF
        canonical=(b'[CALL] 0x80004000 lr=0x80004004 r3=0x1 r4=0x2 '
                   b'r5=0x3 r6=0x4 r7=0x5 r13=0x6 r1=0x7'+bytes([10]))
        malformed=b'[CALL] 0x80004000 lr=0x80004004'+bytes([10])
        self.assertEqual(SUCCESS.count(HANDOFF),1)
        interleaved=SUCCESS.replace(HANDOFF,canonical+HANDOFF)
        flags={'NWII_TRACE':'1','NWII_TRACE_CALLS':'0',
               'UNDERCOVER_V1103_POSTALARM_TIME':'1',
               'UNDERCOVER_V1095_AFTER_ALARM':'1',
               'UNDERCOVER_V1048_THIRD_ALARM':'1'}
        cases=(
            ('no_calls',SUCCESS,True,True,False),
            ('filtered_interior',interleaved,True,False,True),
            ('filtered_but_extra',interleaved+b'BAD'+bytes([10]),False,False,True),
            ('postterminal',SUCCESS+canonical,False,False,False),
            ('malformed_prefix',malformed+SUCCESS,True,True,False),
        )
        for name,log,passed,raw_passed,removed in cases:
            with self.subTest(case=name),TemporaryDirectory() as td:
                root=Path(td);launch=root/'launch';launch.mkdir()
                def run(args,path,seconds,*,env,cwd,timeout_status):
                    self.assertEqual(env['NWII_TRACE_CALLS'],'1')
                    path.write_bytes(log)
                    timeout_status['expired']=False
                    return 0
                from io import StringIO
                from contextlib import redirect_stdout
                public=StringIO()
                with redirect_stdout(public):
                    result=trace_v1402_callback_control(
                        root/'owner.exe',root/'private.dol',
                        root/'config.toml',launch,flags,
                        run=run,trace_enabled=False,call_debug=True)
                self.assertIn(f'verified={int(passed)} ',result)
                self.assertIn(f'raw_strict={int(raw_passed)} '
                              f'call_rows_removed={int(removed)} ',result)
                self.assertIn('calls=1 boot_verified=0',result)
                self.assertNotIn('0x8000',result+public.getvalue())
                self.assertNotIn('private.dol',result+public.getvalue())

    def test_silenced_debug_call_control_retains_entry_guard_and_strict_audit(self):
        # Pinned NWiiRecomp trace_call filters NWII_TRACE_ONLY before cout.
        # FFFFFFFF cannot match a valid translated Wii entry address.
        from test_windows_success_callback_v1402 import SUCCESS
        flags={'NWII_TRACE':'1','NWII_TRACE_CALLS':'0',
               'UNDERCOVER_V1103_POSTALARM_TIME':'1',
               'UNDERCOVER_V1095_AFTER_ALARM':'1',
               'UNDERCOVER_V1048_THIRD_ALARM':'1'}
        canonical=(b'[CALL] 0x80004000 lr=0x80004004 r3=0x1 r4=0x2 '
                   b'r5=0x3 r6=0x4 r7=0x5 r13=0x6 r1=0x7'+bytes([10]))
        from trace_calls import call_entry
        self.assertIsNotNone(call_entry(canonical.rstrip(bytes([10]))))
        for raw,passed in ((SUCCESS,True),(canonical+SUCCESS,False),
                           (SUCCESS+canonical,False)):
            with self.subTest(passed=passed,raw_has_call=canonical in raw):
                with TemporaryDirectory() as td:
                    root=Path(td);launch=root/'launch';launch.mkdir()
                    seen=[]
                    def run(args,log,deadline,*,env,cwd,timeout_status):
                        seen.append((tuple(args),dict(env),cwd))
                        log.write_bytes(raw)
                        timeout_status['expired']=False
                        return 0
                    from contextlib import redirect_stdout
                    from io import StringIO
                    public=StringIO()
                    with redirect_stdout(public):
                        line=trace_v1402_callback_control(
                            root/'owner.exe',root/'private.dol',
                            root/'config.toml',launch,flags,run=run,
                            trace_enabled=False,call_debug=True,silenced=True)
                    self.assertIn(f'verified={int(passed)} ',line)
                    if not passed:
                        self.assertIn('reason=silenced_call_output',line)
                    self.assertIn('calls=1 silenced=1 boot_verified=0',line)
                    self.assertEqual(len(seen),1)
                    self.assertEqual(seen[0][1]['NWII_TRACE_ONLY'],'FFFFFFFF')
                    self.assertEqual(seen[0][1]['NWII_TRACE_CALLS'],'1')
                    self.assertEqual(seen[0][1]['NWII_TRACE'],'0')
                    self.assertNotIn('UNDERCOVER_V1103_POSTALARM_TIME',seen[0][1])
                    self.assertEqual(seen[0][2],launch/'v1402-control-debug-silenced')
                    self.assertEqual(seen[0][1]['HOME'],str(seen[0][2]))
                    self.assertNotIn('0x8000',line+public.getvalue())
                    self.assertNotIn('private.dol',line+public.getvalue())
                    with self.assertRaisesRegex(BuildError,'v1403_control_replay'):
                        trace_v1402_callback_control(
                            root/'owner.exe',root/'private.dol',root/'config.toml',
                            launch,flags,run=run,trace_enabled=False,
                            call_debug=True,silenced=True)
        with TemporaryDirectory() as td:
            root=Path(td);launch=root/'launch';launch.mkdir()
            for extra in ({'silenced':True},
                          {'trace_enabled':True,'call_debug':True,'silenced':True},
                          {'trace_enabled':False,'call_debug':True,'replay':True,'silenced':True},
                          {'trace_enabled':False,'call_debug':True,'silenced':'true'}):
                with self.subTest(extra=extra):
                    with self.assertRaisesRegex(BuildError,'v1403_control_activation'):
                        trace_v1402_callback_control(
                            root/'owner.exe',root/'private.dol',
                            root/'config.toml',launch,flags,run=lambda *a,**kw:0,
                            **extra)
            polluted=flags|{'NWII_TRACE_ONLY':'FFFFFFFF'}
            with self.assertRaisesRegex(BuildError,'v1403_control_activation'):
                trace_v1402_callback_control(
                    root/'owner.exe',root/'private.dol',root/'config.toml',
                    launch,polluted,run=lambda *a,**kw:0,
                    trace_enabled=False,call_debug=True,silenced=True)
            self.assertFalse(any(launch.iterdir()))

    def test_untraced_callback_replay_after_debug_is_strict_and_isolated(self):
        # A/B/A can expose launch-order warm-up without weakening the audit.
        from test_windows_success_callback_v1402 import SUCCESS
        flags={'NWII_TRACE':'1','NWII_TRACE_CALLS':'0',
               'UNDERCOVER_V1103_POSTALARM_TIME':'1',
               'UNDERCOVER_V1095_AFTER_ALARM':'1',
               'UNDERCOVER_V1048_THIRD_ALARM':'1'}
        with TemporaryDirectory() as td:
            root=Path(td); launch=root/'launch'; launch.mkdir()
            seen=[]
            def run(args,log,deadline,*,env,cwd,timeout_status):
                seen.append((tuple(args),dict(env),cwd))
                log.write_bytes(SUCCESS)
                timeout_status['expired']=False
                return 0
            from io import StringIO
            from contextlib import redirect_stdout
            with redirect_stdout(StringIO()):
                first=trace_v1402_callback_control(
                    root/'owner.exe',root/'private.dol',root/'config.toml',
                    launch,flags,run=run,trace_enabled=False)
                again=trace_v1402_callback_control(
                    root/'owner.exe',root/'private.dol',root/'config.toml',
                    launch,flags,run=run,trace_enabled=False,replay=True)
            self.assertIn('verified=1 reason=matched calls=0 boot_verified=0',first)
            self.assertIn('verified=1 reason=matched calls=0 replay=1 boot_verified=0',again)
            self.assertEqual(len(seen),2)
            self.assertEqual(seen[0][0],seen[1][0])
            self.assertEqual(seen[0][1]['NWII_TRACE_CALLS'],seen[1][1]['NWII_TRACE_CALLS'])
            self.assertEqual(seen[0][1]['NWII_TRACE'],seen[1][1]['NWII_TRACE'])
            self.assertEqual(seen[0][1]['NWII_TRACE'],'0')
            for _,env,cwd in seen:
                self.assertNotIn('UNDERCOVER_V1103_POSTALARM_TIME',env)
                self.assertEqual(env['HOME'],str(cwd))
                self.assertEqual(env['USERPROFILE'],str(cwd))
            self.assertNotEqual(seen[0][2],seen[1][2])
            self.assertEqual(seen[0][2].name,'v1402-control-untraced')
            self.assertEqual(seen[1][2].name,'v1402-control-untraced-replay')
            with self.assertRaisesRegex(BuildError,'v1403_control_replay'):
                trace_v1402_callback_control(
                    root/'owner.exe',root/'private.dol',root/'config.toml',
                    launch,flags,run=run,trace_enabled=False,replay=True)
            for trace_enabled,call_debug in ((True,False),(False,True)):
                with self.assertRaisesRegex(BuildError,'v1403_control_activation'):
                    trace_v1402_callback_control(
                        root/'owner.exe',root/'private.dol',root/'config.toml',
                        launch,flags,run=run,trace_enabled=trace_enabled,
                        call_debug=call_debug,replay=True)
            self.assertEqual(flags['UNDERCOVER_V1103_POSTALARM_TIME'],'1')

    def test_v1402_control_only_runs_in_traced_failed_v1403(self):
        src=inspect.getsource(build)
        self.assertIn('if owner_native_success_time and not ok and trace_capture:',src)
        self.assertIn('trace_v1402_callback_control(',src)
        self.assertIn('exe,dol,config,launch,env,trace_enabled=False)',src)
        self.assertIn('call_debug=True),flush=True)',src)
        self.assertIn('replay=True),flush=True)',src)
        self.assertIn('call_debug=True,silenced=True),flush=True)',src)
        self.assertLess(src.index('row,ok=inspect_success_time(raw,rc'),
                        src.index('if owner_native_success_time and not ok and trace_capture:'))
        self.assertLess(src.index('if owner_native_success_time and not ok and trace_capture:'),
                        src.index('if owner_native_success_time and not ok:'))
        from windows_full_build_v426 import trace_v1402_callback_control as control
        with TemporaryDirectory() as td:
            root=Path(td);launch=root/'launch';launch.mkdir()
            flags={'NWII_TRACE':'1','NWII_TRACE_CALLS':'0',
                   'UNDERCOVER_V1103_POSTALARM_TIME':'1',
                   'UNDERCOVER_V1095_AFTER_ALARM':'1',
                   'UNDERCOVER_V1048_THIRD_ALARM':'1'}
            for key in flags:
                malformed=flags.copy()
                malformed.pop(key)
                with self.subTest(missing=key),self.assertRaisesRegex(
                        BuildError,'v1403_control_activation'):
                    control(root/'owner.exe',root/'private.dol',root/'config.toml',
                            launch,malformed,run=lambda *args,**kwargs:None)
            self.assertFalse((launch/'v1402-control').exists())
            def invalid_runner(args,log,seconds,*,env,cwd,timeout_status):
                log.write_bytes(b'X'*(8*1024*1024+1))
                timeout_status['expired']=False
                return 0
            with self.assertRaisesRegex(BuildError,'v1403_control_log'):
                control(root/'owner.exe',root/'private.dol',root/'config.toml',
                        launch,flags,run=invalid_runner)
            with self.assertRaisesRegex(BuildError,'v1403_control_replay'):
                control(root/'owner.exe',root/'private.dol',root/'config.toml',
                        launch,flags,run=invalid_runner)

    def test_original_v1403_debug_call_mode_reuses_v1402_launch_and_strict_audit(self):
        # The authenticated same-PE controls passed V1402 only with the
        # pinned debug-call runtime option. Re-run the *full* original time
        # route with that opt-in; do not activate C++ scope tracing as well.
        from unittest.mock import patch
        from windows_full_build_v426 import native_call_trace_launch_flag
        from trace_calls import audit_view
        from windows_success_time_v1403 import inspect as time_inspect
        from test_windows_success_time_v1403 import SUCCESS
        with patch.dict('os.environ', {'UNDERCOVER_NATIVE_TRACE_SUMMARY': '1'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'1')
            self.assertEqual(native_call_trace_launch_flag(False,True),'0')
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
        with patch.dict('os.environ', {'UNDERCOVER_NATIVE_TRACE_SUMMARY': '0'}):
            self.assertEqual(native_call_trace_launch_flag(False,False),'0')
        # A real pinned-runtime canonical call trace may be interleaved before
        # the final terminal, but any continued entry after it is a failure.
        line=(b'[CALL] 0x8000403C lr=0x8000401C '
              b'r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 '
              b'r13=0x0 r1=0x80000000')
        self.assertTrue(time_inspect(audit_view(
            line+b'\n'+SUCCESS.replace(b'V1103_POSTALARM_TIME_RETURN',
                                        line+b'\nV1103_POSTALARM_TIME_RETURN')),0)[1])
        self.assertFalse(time_inspect(audit_view(
            SUCCESS+line+b'\n'),0)[1])
        self.assertFalse(time_inspect(audit_view(
            SUCCESS+b'[CALL] corrupted\n'),0)[1])

    def test_owner_gate_is_private_default_off_and_cleans_up(self):
        flow=(HERE.parents[1]/'.github/workflows/wii-v1403-windows-time-owner.yml').read_text(encoding='utf-8')
        for marker in (
            'needs: source-gates',
            "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
            "contains(github.event.head_commit.message, '[v1403-owner-run]')",
            "contains(github.event.head_commit.message, '[v1403-trace-run]')",
            "contains(github.event.head_commit.message, '[v1403-debug-run]')",
            "UNDERCOVER_NATIVE_TRACE_SUMMARY: ${{ github.event_name == 'push' && contains(github.event.head_commit.message, '[v1403-debug-run]') && '1' || '0' }}",
            "UNDERCOVER_NATIVE_TRACE_CAPTURE: ${{ github.event_name == 'push' && contains(github.event.head_commit.message, '[v1403-trace-run]') && '1' || '0' }}",
            'test_native_call_trace.py', 'test_native_call_trace_owner.py',
            'cancel-in-progress: false',
            'WII_ORIGINAL_DOL_ID','WII_ORIGINAL_ELF_ID',
            '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
            'windows_success_time_full_build_v1403.py',
            'test_windows_success_time_v1403.py',
            'test_windows_success_time_build_v1403.py',
            'test_windows_success_time_owner_v1403.py',
            'Remove original inputs and generated code',
            'if: always()',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker,flow)
        self.assertNotIn('upload-artifact',flow)
        self.assertNotIn('download-artifact',flow)
        for previous in ('wii-v1401-windows-alarm-owner.yml',
                         'wii-v1402-windows-callback-owner.yml'):
            src=(HERE.parents[1]/'.github/workflows'/previous).read_text(encoding='utf-8')
            self.assertNotIn('windows_success_time_full_build_v1403.py',src)


if __name__=='__main__':
    unittest.main()
