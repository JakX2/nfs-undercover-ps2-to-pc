#!/usr/bin/env python3
import os
import contextlib
import io
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from windows_full_build_v426 import (BuildError,CTX,CTX_NEW,SWAP,SWAP_NEW,MAIN,MAIN_NEW,CMAKE,CMAKE_NEW,TRACE,INTERPRETER,ENTRY,NEXT,synthetic_dol,portable_patch,generated_patch,validate_pe,command,bounded_msvc_errors)
from windows_full_build_v426 import run_stage
from windows_full_build_v426 import native_call_trace_launch_flag, SYNTH_FUNCTION_ANCHOR, SYNTH_FUNCTION
from unittest.mock import patch

def pe_fixture():
    raw=bytearray(1024);raw[:2]=b'MZ';struct.pack_into('<I',raw,0x3c,128)
    raw[128:132]=b'PE\0\0';struct.pack_into('<HHIIIHH',raw,132,0x8664,1,0,0,0,240,0x22)
    opt=152;struct.pack_into('<H',raw,opt,0x20b);struct.pack_into('<I',raw,opt+16,0x1000);struct.pack_into('<I',raw,opt+56,0x2000)
    sec=opt+240;raw[sec:sec+5]=b'.text';struct.pack_into('<IIII',raw,sec+8,16,0x1000,512,512);struct.pack_into('<I',raw,sec+36,0x60000020);raw[512]=0xc3
    return bytes(raw)

class Tests(unittest.TestCase):
    def test_synthetic_swap_is_independent_of_debug_call_tracing(self):
        # Recompiled PowerPC bl may call another C++ function directly,
        # bypassing run_game dispatch. Validate at the native target entry.
        self.assertIn('nwii::runtime::trace_call(0x80004020, ctx)',SYNTH_FUNCTION_ANCHOR)
        self.assertIn('V426_SYNTHETIC_SWAP verified=',SYNTH_FUNCTION)
        self.assertIn('ctx.mmu.read32(0x80001000u) == 0x78563412u',SYNTH_FUNCTION)
        self.assertIn('ctx.pc == 0x80004020u',SYNTH_FUNCTION)
        self.assertIn('ctx.lr == 0x8000401cu',SYNTH_FUNCTION)
        with patch.dict(os.environ, {'UNDERCOVER_NATIVE_TRACE_SUMMARY':'0'}):
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
            self.assertEqual(native_call_trace_launch_flag(False,False),'0')
            self.assertEqual(native_call_trace_launch_flag(False,True),'0')
        with patch.dict(os.environ, {'UNDERCOVER_NATIVE_TRACE_SUMMARY':'1'}):
            self.assertEqual(native_call_trace_launch_flag(True,False),'0')
            self.assertEqual(native_call_trace_launch_flag(False,False),'1')
            self.assertEqual(native_call_trace_launch_flag(False,True),'0')
        with self.assertRaisesRegex(ValueError,'synthetic_trace_capture'):
            native_call_trace_launch_flag(True,True)
        for args in ((1,False),(False,0),('yes',True)):
            with self.subTest(args=args),self.assertRaisesRegex(ValueError,'trace_mode'):
                native_call_trace_launch_flag(*args)

    def test_native_msvc_error_codes_public_and_bounded(self):
        # Even when a private generated source path appears in compiler
        # stderr, only allowlisted numeric MSVC and linker IDs may escape.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            log=root/'native_build.log'
            log.write_bytes(
                b'C:\\Private\\original_game.cpp(88): error C2039: game secret\n'
                b'C:\\Private\\other.cpp(11): fatal error C1001: proprietary text\n'
                b'LINK : fatal error LNK1120: secret symbols\n'
                b'D:\\Private\\project.vcxproj : error MSB3073: private command\n'
                b'forged message without compiler code: original bytes\n'
                b'C:\\Private\\next.cpp(22): error C2039: original value\n')
            self.assertEqual(bounded_msvc_errors(log),
                             (('C1001',1),('C2039',2),('LNK1120',1),('MSB3073',1)))
            public=io.StringIO()
            with contextlib.redirect_stdout(public):
                with self.assertRaisesRegex(BuildError,'^native_build_failed$'):
                    run_stage('native_build',[sys.executable,'-c',
                        'import sys; '
                        'sys.stderr.write("error C2039: private source\\n");'
                        'sys.stderr.write("LINK : fatal error LNK1120: secret\\n");'
                        'sys.exit(1)'],root,10)
            safe=public.getvalue()
            self.assertIn('V426_WINDOWS_MSVC_DIAG code=C2039 count=1',safe)
            self.assertIn('V426_WINDOWS_MSVC_DIAG code=LNK1120 count=1',safe)
            self.assertNotIn('secret',safe)
            self.assertNotIn('Private',safe)
            self.assertNotIn('.cpp',safe)
            self.assertNotIn('original_game',safe)
            self.assertEqual(bounded_msvc_errors(root/'missing.log'),())

    def test_native_msvc_diagnostics_do_not_appear_on_success(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            public=io.StringIO()
            with contextlib.redirect_stdout(public):
                run_stage('native_build',[sys.executable,'-c',
                     'print("error C2039: not real")'],root,10)
            self.assertNotIn('V426_WINDOWS_MSVC_DIAG',public.getvalue())

    def test_stage_exit_codes_are_not_host_timeouts(self):
        # Run actual children: a returned 124 must remain a stage failure,
        # while stdout/stderr (standing in for private compiler logs) stay
        # exclusively in runner scratch.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for rc in (0,7,124):
                public=io.StringIO()
                args=[sys.executable,'-c',
                      f'import sys; print("private stdout"); print("private stderr",file=sys.stderr); sys.exit({rc})']
                with self.subTest(rc=rc),contextlib.redirect_stdout(public):
                    if rc:
                        with self.assertRaisesRegex(BuildError,'^native_build_failed$'):
                            run_stage('native_build',args,root,10)
                    else:
                        run_stage('native_build',args,root,10)
                expected=('V426_WINDOWS_STAGE_BEGIN stage=native_build\n'
                          'V426_WINDOWS_STAGE stage=native_build '+
                          ('passed=0 reason=failed\n' if rc else 'passed=1\n'))
                self.assertEqual(public.getvalue(),expected)
                private=(root/'native_build.log').read_text()
                self.assertIn('private stdout',private)
                self.assertIn('private stderr',private)

    def test_stage_deadline_reports_timeout(self):
        with tempfile.TemporaryDirectory() as td:
            public=io.StringIO()
            with contextlib.redirect_stdout(public):
                with self.assertRaisesRegex(BuildError,'^native_build_timeout$'):
                    run_stage('native_build',[sys.executable,'-c',
                              'import time; time.sleep(60)'],Path(td),0.2)
            self.assertEqual(public.getvalue(),
                             'V426_WINDOWS_STAGE_BEGIN stage=native_build\n'
                             'V426_WINDOWS_STAGE stage=native_build passed=0 reason=timeout\n')

    def test_pe_validation(self):
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'test.exe';raw=pe_fixture();exe.write_bytes(raw);validate_pe(exe)
            for at,value,fmt in ((0x3c,0xffffffff,'I'),(132,0x14c,'H'),(150,0x2022,'H'),(152,0x10b,'H'),(168,0,'I'),(168,0x1010,'I'),(408,1000,'I'),(428,0x40000020,'I')):
                bad=bytearray(raw);struct.pack_into('<'+fmt,bad,at,value);exe.write_bytes(bad)
                with self.assertRaises(BuildError,msg=str(at)):validate_pe(exe)
            exe.write_bytes(raw[:200]);self.assertRaises(BuildError,validate_pe,exe)
    def test_portable_patch_and_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);ctx=root/'nWiiRuntime/include/runtime/cpu_context.h';rec=root/'nWiiRecomp/src/recompiler.cpp'
            for p in (ctx,rec):p.parent.mkdir(parents=True)
            ctx.write_text(CTX);rec.write_text(SWAP)
            with self.assertRaises(BuildError):portable_patch(root)
            self.assertEqual(ctx.read_text(),CTX);rec.write_text(SWAP+'v); '+SWAP+'w);')
            portable_patch(root);self.assertEqual(ctx.read_text(),CTX_NEW);self.assertEqual(rec.read_text().count(SWAP_NEW),2);portable_patch(root)
    def test_generated_patch_atomic_validation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);main=root/'nWiiRuntime/src/core/main.cpp';cm=root/'CMakeLists.txt';stubs=root/'nWiiRuntime/src/core/os_hle_stubs.cpp';interp=root/'nWiiRuntime/src/hle/interpreter.cpp';shard=root/'output_0.cpp'
            for p in (main,stubs,interp):p.parent.mkdir(parents=True,exist_ok=True)
            main.write_text(MAIN);cm.write_text(CMAKE);stubs.write_text(TRACE)
            shard.write_text(SYNTH_FUNCTION_ANCHOR);interp.write_text(INTERPRETER[0])
            with self.assertRaises(BuildError):generated_patch(root,True)
            self.assertEqual(main.read_text(),MAIN);self.assertEqual(cm.read_text(),CMAKE)
            self.assertEqual(shard.read_text(),SYNTH_FUNCTION_ANCHOR)
            self.assertEqual(stubs.read_text(),TRACE)
            interp.write_text('\n'.join(INTERPRETER));generated_patch(root,True)
            self.assertEqual(main.read_text(),MAIN_NEW);self.assertEqual(cm.read_text(),CMAKE_NEW)
            self.assertIn('V426_SYNTHETIC_SWAP verified=',shard.read_text())
            self.assertEqual(stubs.read_text(),TRACE)
            self.assertEqual(interp.read_text().count('std::_Exit(83)'),2)
            before=shard.read_bytes()
            with self.assertRaises(BuildError):generated_patch(root,True)
            self.assertEqual(shard.read_bytes(),before)

    def test_synthetic_function_unique_owner_or_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);main=root/'nWiiRuntime/src/core/main.cpp';cm=root/'CMakeLists.txt';interp=root/'nWiiRuntime/src/hle/interpreter.cpp'
            for p in (main,interp):p.parent.mkdir(parents=True,exist_ok=True)
            main.write_text(MAIN);cm.write_text(CMAKE)
            interp.write_text('\n'.join(INTERPRETER))
            with self.assertRaisesRegex(BuildError,'synthetic_function_seam'):
                generated_patch(root,True)
            self.assertEqual(main.read_text(),MAIN)
            a=root/'output_0.cpp';b=root/'output_1.cpp'
            a.write_text(SYNTH_FUNCTION_ANCHOR)
            b.write_text(SYNTH_FUNCTION_ANCHOR)
            with self.assertRaisesRegex(BuildError,'synthetic_function_seam'):
                generated_patch(root,True)
            self.assertEqual(a.read_text(),SYNTH_FUNCTION_ANCHOR)
            self.assertEqual(b.read_text(),SYNTH_FUNCTION_ANCHOR)
            self.assertEqual(main.read_text(),MAIN)

    def test_synthetic_encodings(self):
        raw=synthetic_dol();self.assertEqual(struct.unpack_from('>I',raw,0xe0)[0],ENTRY)
        w=struct.unpack_from('>9I',raw,256)
        self.assertEqual((w[4]>>26,(w[4]>>1)&1023,w[5]>>26,(w[5]>>1)&1023),(31,662,31,534))
        self.assertEqual(ENTRY+24+(w[6]&0x3fffffc),NEXT)
    def test_real_pe_when_toolchain_present(self):
        clang=shutil.which('clang-cl');link=shutil.which('lld-link')
        if not clang or not link:self.skipTest('COFF cross compiler unavailable')
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);src=root/'fixture.cpp';obj=root/'fixture.obj';exe=root/'fixture.exe';src.write_text('extern "C" int entry(){return 0;}')
            subprocess.run([clang,'/nologo','/c','/GS-','/O1','/Fo'+str(obj),str(src)],check=True,capture_output=True)
            subprocess.run([link,'/entry:entry','/subsystem:console','/nodefaultlib','/machine:x64','/out:'+str(exe),str(obj)],check=True,capture_output=True)
            validate_pe(exe)
    @unittest.skipIf(os.name=='nt','GCC/UBSan comparison is a Linux test; Windows executes translated swaps under MSVC')
    def test_portable_swap_cpp(self):
        cc=shutil.which('g++')
        if not cc:self.skipTest('GCC unavailable')
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);src=root/'test.cpp';exe=root/'test'
            src.write_text('#include <cstdint>\nstruct CPUContext {\n'+CTX_NEW[:-len(CTX)]+'};\nint main(){for(uint32_t i=0;i<100000;++i){uint32_t x=i*2654435761u; if(CPUContext::portable_bswap32(x)!=__builtin_bswap32(x))return 1;}return 0;}')
            subprocess.run([cc,'-std=c++20','-Wall','-Wextra','-Werror','-fsanitize=undefined',str(src),'-o',str(exe)],check=True,capture_output=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__':unittest.main()
