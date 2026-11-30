#!/usr/bin/env python3
"""No-original trace controls and owner-private summary tests."""
import inspect
import os
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'native_recomp'))
from windows_full_build_v426 import (build,native_scope_trace_public,
                                    native_scope_owner_site_public,
                                    native_scope_exit_origin_public)
import apply_host_main_trace as host_main


class OwnerTraceContract(unittest.TestCase):
    def test_trace_capture_off_unless_explicit_opt_in(self):
        src=inspect.getsource(build)
        for marker in (
            "os.environ.get('UNDERCOVER_NATIVE_TRACE_CAPTURE')=='1'",
            "not synthetic and",
            "run_stage('native_trace_emitter'",
            "'hle_bootstrap/apply_call_trace.py'",
            "run_stage('native_trace_host_entry'",
            "'hle_bootstrap/apply_host_main_trace.py'",
            "run_stage('native_trace_exits'",
            "'--require-owner-observer'",
            "'hle_bootstrap/apply_generated_exit_trace.py'",
            "' /DNWII_CALL_TRACE=1' if trace_capture else ''",
            "NWII_TRACE_CALLS=native_call_trace_launch_flag(synthetic,trace_capture)",
            "env.update(NWII_TRACE='1',NWII_TRACE_OUT=str(launch))",
            "print(native_scope_trace_public(launch),flush=True)",
            "if not synthetic and native_call_trace_enabled() and not trace_capture:",
        ):
            with self.subTest(marker=marker):self.assertIn(marker,src)
        self.assertLess(src.index("run_stage('native_trace_emitter'"),
                        src.index("run_stage('translator_config'"))
        self.assertLess(src.index("run_stage('native_trace_host_entry'"),
                        src.index("run_stage('native_trace_exits'"))
        self.assertLess(src.index("run_stage('native_trace_exits'"),
                        src.index("run_stage('native_config'"))
        self.assertLess(src.index("run_stage('native_trace_exits'"),
                        src.index("rc=command([exe,dol,config]"))


    def test_trace_host_main_returns_before_guest_scope(self):
        # Actual C++ translation is not needed to exercise a host main exit.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'generated'
            core=root/'nWiiRuntime/src/core'
            includes=root/'nWiiRuntime/include'
            core.mkdir(parents=True)
            (includes/'runtime').mkdir(parents=True)
            (includes/'runtime/call_trace.h').write_bytes(
                (HERE/'call_trace.h').read_bytes())
            source=core/'main.cpp'
            good='void SDL_SetMainReady() {}\n'+host_main.MAIN+'\n  return 13;\n}\n'
            source.write_text('int main() {return 1;}\n',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'host_main_seam'):
                host_main.install(root)
            self.assertEqual(source.read_text(), 'int main() {return 1;}\n')
            source.write_text(good,encoding='utf-8')
            host_main.install(root)
            patched=source.read_text()
            self.assertIn(host_main.ACTIVATE,patched)
            self.assertEqual(patched.count(host_main.INCLUDE),1)
            with self.assertRaisesRegex(ValueError,'host_main_seam'):
                host_main.install(root)
            self.assertEqual(source.read_text(),patched)
            cmake=root/'CMakeLists.txt'
            cmake.write_text(
                'cmake_minimum_required(VERSION 3.20)\n'
                'project(HostMainTrace LANGUAGES CXX)\n'
                'set(CMAKE_CXX_STANDARD 20)\n'
                +''.join(
                    f'add_executable(host_{flag} "{source.as_posix()}")\n'
                    f'target_include_directories(host_{flag} PRIVATE "{includes.as_posix()}")\n'
                    f'target_compile_definitions(host_{flag} PRIVATE NWII_CALL_TRACE={flag})\n'
                    for flag in (0,1)),
                encoding='utf-8')
            args=['cmake','-S',str(root),'-B',str(root/'build')]
            if os.name=='nt':args+=['-G','Visual Studio 17 2022','-A','x64']
            proc=subprocess.run(args,capture_output=True,timeout=90)
            self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
            proc=subprocess.run(
                ['cmake','--build',str(root/'build'),'--config','Release','--parallel','2'],
                capture_output=True,timeout=180)
            self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
            report=root/'native_trace.private.txt'
            env=os.environ.copy()
            env.update(NWII_TRACE_OUT=str(root))
            for flag,enabled in ((1,'1'),(1,'0'),(0,'1')):
                with self.subTest(trace_compile=flag,trace_env=enabled):
                    env['NWII_TRACE']=enabled
                    exe=root/'build'/(
                        f'Release/host_{flag}.exe' if os.name=='nt' else f'host_{flag}')
                    proc=subprocess.run([exe],env=env,capture_output=True,timeout=15)
                    self.assertEqual(proc.returncode,13,proc.stdout+proc.stderr)
                    self.assertNotIn(b'PRIVATE OWNER TRACE',proc.stdout)
                    expected=(flag==1 and enabled=='1')
                    self.assertEqual(report.exists(),expected)
                    if expected:
                        data=report.read_text(encoding='utf-8')
                        self.assertIn('stop=normal_process_exit code=-1',data)
                        self.assertIn('entries=0 leaves=0 hle=0 resumes=0',data)
                        self.assertIn('last=none depth=0',data)
                        report.unlink()

    def test_public_summary_never_prints_original_addresses_or_names(self):
        with tempfile.TemporaryDirectory() as td:
            launch=Path(td)
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=absent boot_verified=0')
            private=launch/'native_trace.private.txt'
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=0 entries=12 leaves=11 hle=1 resumes=9 coalesced=5000 unknown=2 last=leave depth=0\n'
                'head seq=0 kind=1 addr=0x80004000 pc=0x80004000 lr=0x80004500 name=OSInit\n',
                encoding='utf-8')
            line=native_scope_trace_public(launch)
            self.assertEqual(line,
                'NATIVE_SCOPE_TRACE status=ok entries=12 leaves=11 hle=1 '
                'resumes=9 coalesced=5000 unknown=2 stop=explicit_zero last=leave depth=0 boot_verified=0')
            self.assertNotIn('0x8000',line)
            self.assertNotIn('OSInit',line)
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=normal_process_exit code=-1 entries=12 leaves=11 hle=1 resumes=9 coalesced=5000 unknown=2 last=leave depth=0\n'
                'head seq=0 kind=1 addr=0x80004000 pc=0x80004000 lr=0x80004500 name=OSInit\n',
                encoding='utf-8')
            normal=native_scope_trace_public(launch)
            self.assertEqual(normal,
                'NATIVE_SCOPE_TRACE status=ok entries=12 leaves=11 hle=1 '
                'resumes=9 coalesced=5000 unknown=2 stop=normal_process_exit last=leave depth=0 boot_verified=0')
            self.assertNotIn('0x8000',normal)
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=1 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=0\n',
                encoding='utf-8')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=0 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 last=0x80001234 depth=0\n',
                encoding='utf-8')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_text(
                'PRIVATE OWNER TRACE. Never publish or upload.\n'
                'stop=explicit_zero code=0 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=33\n'
                'frame0=0x80001234\n',encoding='utf-8')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_text('guest PC 0x80001234\n')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')
            private.write_bytes(b'PRIVATE OWNER TRACE. Never publish or upload.\n'
                                +b'stop=explicit_zero code=0 entries=1 leaves=1 hle=0 resumes=0 coalesced=0 unknown=0 ')
            self.assertEqual(native_scope_trace_public(launch),
                             'NATIVE_SCOPE_TRACE status=invalid boot_verified=0')


    def test_owner_site_classification_is_bounded_and_redacted(self):
        with tempfile.TemporaryDirectory() as td:
            launch=Path(td)
            private=launch/'native_trace.private.txt'
            self.assertEqual(native_scope_owner_site_public(launch),
                             'NATIVE_TRACE_OWNER_SITE status=absent boot_verified=0')
            header='PRIVATE OWNER TRACE. Never publish or upload.\n'
            base=('stop=explicit_nonzero code={code} entries=12 leaves=11 '
                  'hle=1 resumes=9 coalesced=5000 unknown=2 '
                  'last=enter depth=3\n')
            for code,site,expected in (
                (126,7,'source=owner_observer ordinal=7 code_class=code_126'),
                (83,1,'source=owner_observer ordinal=1 code_class=code_83'),
                (5,0,'source=other ordinal=0 code_class=other_nonzero'),
            ):
                with self.subTest(code=code,site=site):
                    private.write_text(header+base.format(code=code)+
                                       f'owner_exit_site={site}\n'
                                       'frame0=0x80004000\n')
                    row=native_scope_owner_site_public(launch)
                    self.assertIn(expected,row)
                    self.assertTrue(row.endswith('boot_verified=0'))
                    self.assertNotIn('0x',row)
                    self.assertNotIn('frame',row)
            for raw in (
                header+base.format(code=126)+'owner_exit_site=20001\n',
                header+base.format(code=126)+'owner_exit_site=-1\n',
                header+base.format(code=126)+'owner_exit_site=7 guest_pc=0x80004000\n',
                header+base.format(code=126),
            ):
                private.write_text(raw)
                self.assertEqual(native_scope_owner_site_public(launch),
                                 'NATIVE_TRACE_OWNER_SITE status=invalid boot_verified=0')
            private.write_text(header+
                'stop=normal_process_exit code=-1 entries=12 leaves=11 '
                'hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=0\n'
                'owner_exit_site=3\n')
            self.assertEqual(native_scope_owner_site_public(launch),
                             'NATIVE_TRACE_OWNER_SITE status=invalid boot_verified=0')
            private.write_text(header+
                'stop=normal_process_exit code=-1 entries=12 leaves=11 '
                'hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=0\n'
                'owner_exit_site=0\n')
            self.assertIn('code_class=host',native_scope_owner_site_public(launch))

    def test_source_workflow_matches_site_indexed_owner_only(self):
        flow=(HERE.parents[1]/'.github/workflows/wii-hle-trace-source.yml').read_text(encoding='utf-8')
        self.assertIn("grep -q 'NWII_TRACE_EXIT_SITE(1,42)'",flow)
        self.assertIn("NWII_TRACE_EXIT_SITE\\(1,126\\)",flow)
        self.assertIn("grep -q 'NWII_TRACE_EXIT_CLASS(6,9)'",flow)
        self.assertIn("Select-String -Quiet 'NWII_TRACE_EXIT_CLASS\\(6,7\\)'",flow)
        self.assertNotIn("grep -q 'NWII_TRACE_EXIT(42)'",flow)


    def test_exit_origin_reports_fixed_file_category_without_guest_data(self):
        with tempfile.TemporaryDirectory() as td:
            launch=Path(td)
            private=launch/'native_trace.private.txt'
            self.assertEqual(native_scope_exit_origin_public(launch),
                             'NATIVE_TRACE_EXIT_ORIGIN status=absent boot_verified=0')
            header='PRIVATE OWNER TRACE. Never publish or upload.\n'
            summary=('stop=explicit_nonzero code=126 entries=12 leaves=11 '
                     'hle=0 resumes=0 coalesced=0 unknown=0 '
                     'last=enter depth=3\n')
            kinds=('other','owner_observer','owner_support',
                   'runtime_source','translated_function',
                   'translated_dispatch','runtime_header')
            for n,name in enumerate(kinds):
                with self.subTest(origin=n):
                    private.write_text(header+summary+
                                       f'owner_exit_site={1 if n==1 else 0}\n'
                                       f'exit_origin={n}\n'
                                       'frame0=0x80004000\n')
                    row=native_scope_exit_origin_public(launch)
                    self.assertEqual(row,'NATIVE_TRACE_EXIT_ORIGIN status=ok '
                                           f'category={name} boot_verified=0')
                    self.assertNotIn('0x',row)
                    self.assertNotIn('frame',row)
            for record in ('exit_origin=7','exit_origin=-1','exit_origin=03',
                           'exit_origin=4 guest_pc=0x80004000',
                           'exit_origin=nonnumber',''):
                private.write_text(header+summary+'owner_exit_site=0\n'+record+'\n')
                self.assertEqual(native_scope_exit_origin_public(launch),
                                 'NATIVE_TRACE_EXIT_ORIGIN status=invalid boot_verified=0')
            private.write_text(header+summary+
                               'owner_exit_site=4\nexit_origin=3\n')
            self.assertEqual(native_scope_exit_origin_public(launch),
                             'NATIVE_TRACE_EXIT_ORIGIN status=invalid boot_verified=0')
            private.write_text(header+
                'stop=normal_process_exit code=-1 entries=12 leaves=11 '
                'hle=0 resumes=0 coalesced=0 unknown=0 last=leave depth=0\n'
                'owner_exit_site=0\nexit_origin=0\n')
            self.assertIn('category=other',native_scope_exit_origin_public(launch))

    def test_trace_is_not_a_boot_verifier(self):
        src=inspect.getsource(build)
        self.assertIn('if owner_native_success_time:',src)
        self.assertNotIn("if trace_capture:\n        ok=True",src)


if __name__=='__main__':
    unittest.main()
