#!/usr/bin/env python3
"""Original-free native call tracer: source contracts and compiled C++ probe."""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import apply_call_trace as emitter
import apply_generated_exit_trace as exits


class NativeTrace(unittest.TestCase):
    def test_upstream_emitter_patch_idempotent_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            recomp=root/emitter.RECOMP
            recomp.parent.mkdir(parents=True)
            (root/emitter.HEADER).parent.mkdir(parents=True)
            # Original-free seam fixture; separately check exact pinned source
            # against the real public NWiiRecomp in the workflow.
            body='/* public synthetic seam fixture */\n'+'//x\n'*3100
            for needle,_,count in emitter.CHANGES:
                body+=((needle+'\n')*count)
            recomp.write_text(body,encoding='utf-8')
            self.assertEqual(emitter.install(root),'installed')
            self.assertEqual(emitter.install(root),'already')
            patched=recomp.read_text(encoding='utf-8')
            self.assertEqual(patched.count(emitter.ACTIVE),4)
            self.assertEqual(patched.count(emitter.UNKNOWN),2)
            self.assertIn('runtime/call_trace.h',patched)
            self.assertEqual((root/emitter.HEADER).read_text(encoding='utf-8'),
                             (HERE/'call_trace.h').read_text(encoding='utf-8'))
            recomp.write_text(body.replace('            default:', '            OTHER:',1),
                              encoding='utf-8')
            # Check every refusal is truly pre-write: no partially edited file.
            (root/emitter.HEADER).unlink()
            before=recomp.read_bytes()
            with self.assertRaisesRegex(ValueError,'source_seam'):
                emitter.install(root)
            self.assertEqual(recomp.read_bytes(),before)
            self.assertFalse((root/emitter.HEADER).exists())

    def test_generated_exit_patch_preserves_exit_code_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            runtime=root/'nWiiRuntime'
            (runtime/'src/core').mkdir(parents=True)
            (runtime/'include/runtime').mkdir(parents=True)
            tracer=runtime/'include/runtime/call_trace.h'
            tracer.write_text('#pragma once\nvoid trace_exit_wrapper(){std::_Exit(99);}\n')
            header=runtime/'include/undercover/wii_second_ack_live_v958.h'
            header.parent.mkdir(parents=True)
            header.write_text('#pragma once\nvoid observer(){std::_Exit(9);}\n')
            shard=root/'output_0.cpp'
            main=root/'main_output.cpp'
            core=runtime/'src/core/guest.cpp'
            shard.write_text('void a(){std::_Exit(0);}\n')
            main.write_text('void b(){}\n')
            core.write_text('void c(){std::_Exit(7);}\n')
            # Fail before touching any source if the real owner observer
            # header has not been composed into the generated runtime.
            header.unlink()
            with self.assertRaisesRegex(ValueError,'generated_owner_observer'):
                exits.install(root,require_owner=True)
            self.assertIn('std::_Exit(7)',core.read_text())
            self.assertIn('std::_Exit(0)',shard.read_text())
            header.write_text('#pragma once\nvoid observer(){std::_Exit(9);}\n')
            self.assertEqual(exits.install(root,require_owner=True),3)
            self.assertIn('NWII_TRACE_EXIT_SITE(1,9)',header.read_text())
            self.assertIn('#include "runtime/call_trace.h"',header.read_text())
            # The tracer must NEVER rewrite its own stop wrapper.
            self.assertIn('std::_Exit(99)',tracer.read_text())
            self.assertNotIn('NWII_TRACE_EXIT(',tracer.read_text())
            self.assertIn('#include "runtime/call_trace.h"',shard.read_text())
            self.assertIn('NWII_TRACE_EXIT_CLASS(4,0)',shard.read_text())
            self.assertIn('NWII_TRACE_EXIT_CLASS(3,7)',core.read_text())
            self.assertEqual(main.read_text(),'void b(){}\n')
            with self.assertRaisesRegex(ValueError,'generated_sites'):
                exits.install(root)
            # No partial write when any file contains both stop forms.
            core.write_text('void c(){std::_Exit(7);NWII_TRACE_EXIT(3);}\n')
            before=shard.read_bytes()
            with self.assertRaisesRegex(ValueError,'generated_partial'):
                exits.install(root)
            self.assertEqual(shard.read_bytes(),before)

    def test_generated_exit_lexer_ignores_comments_and_literals(self):
        src = (
            '// std::_Exit(1) inside a line comment\n'
            '/* std::_Exit(2) inside a block comment */\n'
            'const char *s = "std::_Exit(3)";\n'
            'const char *r = R"tag(std::_Exit(4))tag";\n'
            "const char q = '\\'';\n"
            'void synthetic() {std::_Exit(7);}\n'
        )
        rewritten,count=exits.rewrite_native_exits(src)
        self.assertEqual(count,1)
        self.assertIn('NWII_TRACE_EXIT(7)',rewritten)
        for n in range(1,5):
            self.assertIn(f'std::_Exit({n})',rewritten)
        self.assertEqual(rewritten.count('NWII_TRACE_EXIT('),1)
        with self.assertRaisesRegex(ValueError,'generated_comment'):
            exits.rewrite_native_exits('/* unterminated std::_Exit(3)')

    def test_owner_exit_sites_are_stable_public_source_ordinals(self):
        src=('void a(){std::_Exit(4);}\n'
             '// std::_Exit(99)\n'
             'const char* q="std::_Exit(98)";\n'
             'void b(){std::_Exit(0);}\n')
        owner,count=exits.rewrite_native_exits(src,owner_sites=True)
        self.assertEqual(count,2)
        self.assertIn('NWII_TRACE_EXIT_SITE(1,4)',owner)
        self.assertIn('NWII_TRACE_EXIT_SITE(2,0)',owner)
        self.assertIn('// std::_Exit(99)',owner)
        self.assertIn('"std::_Exit(98)"',owner)
        ordinary,n=exits.rewrite_native_exits(src)
        self.assertEqual(n,2)
        self.assertIn('NWII_TRACE_EXIT(4)',ordinary)
        self.assertNotIn('NWII_TRACE_EXIT_SITE',ordinary)
        tagged,n=exits.rewrite_native_exits(src,origin=4)
        self.assertEqual(n,2)
        self.assertIn('NWII_TRACE_EXIT_CLASS(4,4)',tagged)
        self.assertIn('NWII_TRACE_EXIT_CLASS(4,0)',tagged)
        for invalid in ('4',True,7,-1):
            with self.subTest(invalid=invalid),self.assertRaisesRegex(
                    ValueError,'generated_origin_mode'):
                exits.rewrite_native_exits(src,origin=invalid)
        for flag in ('true',None,1):
            with self.subTest(flag=flag),self.assertRaisesRegex(
                    ValueError,'generated_owner_site_mode'):
                exits.rewrite_native_exits(src,owner_sites=flag)

    def test_compile_and_execute_bounded_original_free_native_trace(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)
            cmake=(dest/'CMakeLists.txt')
            cmake.write_text(
                'cmake_minimum_required(VERSION 3.20)\n'
                'project(NativeTrace LANGUAGES CXX)\n'
                'set(CMAKE_CXX_STANDARD 20)\n'
                'set(CMAKE_CXX_STANDARD_REQUIRED ON)\n'
                f'add_executable(native_probe "{(HERE/"test_call_trace.cpp").as_posix()}")\n'
                f'target_include_directories(native_probe PRIVATE "{HERE.as_posix()}")\n'
                'target_compile_definitions(native_probe PRIVATE NWII_CALL_TRACE=1)\n'
                'if(MSVC)\n'
                '  target_compile_options(native_probe PRIVATE /W4 /utf-8 /Zc:__cplusplus)\n'
                'else()\n'
                '  target_compile_options(native_probe PRIVATE -Wall -Wextra -Werror)\n'
                'endif()\n',
                encoding='utf-8')
            args=['cmake','-S',str(dest),'-B',str(dest/'build')]
            if os.name=='nt':args+=['-G','Visual Studio 17 2022','-A','x64']
            p=subprocess.run(args,capture_output=True,timeout=90)
            self.assertEqual(p.returncode,0,(p.stdout+p.stderr).decode(errors='replace')[-2000:])
            p=subprocess.run(['cmake','--build',str(dest/'build'),'--config','Release','--parallel','2'],
                             capture_output=True,timeout=180)
            self.assertEqual(p.returncode,0,(p.stdout+p.stderr).decode(errors='replace')[-4000:])
            exe=dest/'build'/('Release/native_probe.exe' if os.name=='nt' else 'native_probe')
            self.assertTrue(exe.is_file(),str(exe))
            env=os.environ.copy()
            env['NWII_TRACE']='1'
            env['NWII_TRACE_OUT']=str(dest)
            p=subprocess.run([exe,'check'],env=env,capture_output=True,timeout=15)
            self.assertEqual(p.returncode,0,(p.stdout+p.stderr).decode(errors='replace'))
            self.assertNotIn('NATIVE_SCOPE_TRACE',p.stdout.decode('utf-8'))
            self.assertNotIn('0x8000',p.stdout.decode('utf-8'))
            private=dest/'native_trace.private.txt'
            self.assertTrue(private.is_file())
            data=private.read_text(encoding='utf-8')
            self.assertIn('addr=0x80004000',data)
            self.assertRegex(data,r'entries=2 leaves=3 hle=1 resumes=1 coalesced=4999 unknown=1')
            self.assertIn('stop=explicit_zero code=0',data)
            self.assertIn('unknown=1 last=leave depth=0',data)
            private.unlink()
            # Thousands of distinct synthetic native functions must retain
            # bounded memory and report sizes, not an unbounded call history.
            p=subprocess.run([exe,'overflow'],env=env,capture_output=True,timeout=15)
            self.assertEqual(p.returncode,0,p.stdout+p.stderr)
            self.assertNotIn(b'0x8000',p.stdout)
            self.assertTrue(private.is_file())
            self.assertLess(private.stat().st_size,32768)
            overflow=private.read_text(encoding='utf-8')
            self.assertEqual(overflow.count('first seq='),128)
            self.assertEqual(overflow.count('head seq='),24)
            self.assertEqual(overflow.count('tail seq='),64)
            self.assertIn('last=leave depth=0',overflow)
            private.unlink()
            # Deliberate exit *inside* an active translated host scope
            # captures a bounded, private native call-chain frame.
            p=subprocess.run([exe,'stop-inside'],env=env,capture_output=True,timeout=15)
            self.assertEqual(p.returncode,17,p.stdout+p.stderr)
            self.assertNotIn(b'0x8000',p.stdout)
            self.assertTrue(private.is_file())
            nested=private.read_text(encoding='utf-8')
            self.assertIn('stop=explicit_nonzero code=17',nested)
            self.assertIn('owner_exit_site=0',nested)
            self.assertIn('exit_origin=0',nested)
            self.assertIn('last=enter depth=1',nested)
            self.assertIn('frame0=0x80006000',nested)
            private.unlink()
            # Recursive synthetic native scopes must saturate at 32 frames.
            # The next nine frames are deliberately not published anywhere.
            p=subprocess.run([exe,'deep-stop'],env=env,capture_output=True,timeout=15)
            self.assertEqual(p.returncode,44,p.stdout+p.stderr)
            self.assertNotIn(b'0x8000',p.stdout)
            self.assertTrue(private.is_file())
            deep=private.read_text(encoding='utf-8')
            self.assertIn('stop=explicit_nonzero code=44',deep)
            self.assertIn('last=enter depth=32',deep)
            self.assertEqual(sum(row.startswith('frame') for row in deep.splitlines()),32)
            self.assertIn('frame0=0x80007000',deep)
            self.assertIn('frame31=0x8000707c',deep)
            self.assertNotIn('frame32=',deep)
            private.unlink()
            # Host normal termination must be distinguishable from a PPC
            # guest function returning, and its original exit code retained.
            for mode,exitcode in (('normal',0),('host-exit',5)):
                with self.subTest(normal_process_stop=mode):
                    p=subprocess.run([exe,mode],env=env,capture_output=True,timeout=15)
                    self.assertEqual(p.returncode,exitcode,p.stdout+p.stderr)
                    self.assertNotIn(b'0x8000',p.stdout)
                    report=private.read_text(encoding='utf-8')
                    self.assertIn('stop=normal_process_exit code=-1',report)
                    self.assertIn('unknown=1 last=leave depth=0',report)
                    self.assertRegex(report,
                        r'entries=2 leaves=3 hle=1 resumes=1 coalesced=4999 unknown=1')
                    private.unlink()
            env['NWII_TRACE']='0'
            p=subprocess.run([exe,'disabled'],env=env,capture_output=True,timeout=15)
            self.assertEqual(p.returncode,0)
            self.assertNotIn('NATIVE_SCOPE_TRACE',p.stdout.decode('utf-8'))
            self.assertFalse(private.exists())


    def test_compiled_rewritten_owner_header_exit(self):
        # The lexical rewrite must also compile and capture the *actual*
        # rewritten inline header path. No game code or assets are involved.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'generated'
            runtime=root/'nWiiRuntime'
            include=runtime/'include'
            (runtime/'src').mkdir(parents=True)
            (include/'runtime').mkdir(parents=True)
            tracer=include/'runtime/call_trace.h'
            tracer.write_bytes((HERE/'call_trace.h').read_bytes())
            header=include/'undercover/wii_second_ack_live_v958.h'
            header.parent.mkdir(parents=True)
            header.write_text(
                '#pragma once\n'
                '#include <cstdint>\n'
                '#include <cstdlib>\n'
                'struct CPU {std::uint32_t pc;std::uint32_t lr;};\n'
                '[[noreturn]] inline void synthetic_observer(CPU& ctx) {\n'
                '    NWII_TRACE_SCOPE(0x80006000u,ctx,0);\n'
                '    std::_Exit(23);\n'
                '}\n',
                encoding='utf-8')
            (root/'output_0.cpp').write_text('void unused_shard() {}\n',encoding='utf-8')
            (root/'main_output.cpp').write_text(
                '#include "undercover/wii_second_ack_live_v958.h"\n'
                'int main() {CPU ctx{0x80006000u,0x80006004u}; '
                'synthetic_observer(ctx);}\n',encoding='utf-8')
            self.assertEqual(exits.install(root,require_owner=True),1)
            patched=header.read_text(encoding='utf-8')
            self.assertTrue(patched.startswith('#include "runtime/call_trace.h"\n'))
            self.assertIn('NWII_TRACE_EXIT_SITE(1,23)',patched)
            self.assertNotIn('std::_Exit(23)',patched)
            self.assertIn('std::_Exit(code)',tracer.read_text(encoding='utf-8'))
            cmake=root/'CMakeLists.txt'
            lines=[
                'cmake_minimum_required(VERSION 3.20)',
                'project(RewrittenNativeTrace LANGUAGES CXX)',
                'set(CMAKE_CXX_STANDARD 20)',
                'set(CMAKE_CXX_STANDARD_REQUIRED ON)',
            ]
            for name,flag in (('trace_on',1),('trace_off',0)):
                lines.extend((
                    f'add_executable({name} "{(root/"main_output.cpp").as_posix()}")',
                    f'target_include_directories({name} PRIVATE "{include.as_posix()}")',
                    f'target_compile_definitions({name} PRIVATE NWII_CALL_TRACE={flag})',
                ))
            cmake.write_text('\n'.join(lines)+'\n',encoding='utf-8')
            args=['cmake','-S',str(root),'-B',str(root/'build')]
            if os.name=='nt':args+=['-G','Visual Studio 17 2022','-A','x64']
            p=subprocess.run(args,capture_output=True,timeout=90)
            self.assertEqual(p.returncode,0,(p.stdout+p.stderr).decode(errors='replace')[-2000:])
            p=subprocess.run(
                ['cmake','--build',str(root/'build'),'--config','Release','--parallel','2'],
                capture_output=True,timeout=180)
            self.assertEqual(p.returncode,0,(p.stdout+p.stderr).decode(errors='replace')[-4000:])
            private=root/'native_trace.private.txt'
            env=os.environ.copy()
            env.update(NWII_TRACE='1',NWII_TRACE_OUT=str(root))
            for name,flag,expected in (('trace_on','1',True),
                                       ('trace_on','0',False),
                                       ('trace_off','1',False)):
                with self.subTest(target=name,enable=flag):
                    exe=root/'build'/('Release/'+name+'.exe' if os.name=='nt' else name)
                    self.assertTrue(exe.is_file(),str(exe))
                    env['NWII_TRACE']=flag
                    p=subprocess.run([exe],env=env,capture_output=True,timeout=15)
                    self.assertEqual(p.returncode,23,p.stdout+p.stderr)
                    self.assertNotIn(b'0x8000',p.stdout)
                    self.assertEqual(private.exists(),expected)
                    if expected:
                        report=private.read_text(encoding='utf-8')
                        self.assertIn('stop=explicit_nonzero code=23',report)
                        self.assertIn('owner_exit_site=1',report)
                        self.assertIn('exit_origin=1',report)
                        self.assertIn('last=enter depth=1',report)
                        self.assertIn('frame0=0x80006000',report)
                        private.unlink()


if __name__=='__main__':
    unittest.main()
