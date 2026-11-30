#!/usr/bin/env python3
"""Original-free Windows V1403 original OS-time staging contracts."""
import inspect
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import prepare_windows_success_time_v1403 as a
from windows_transfer_prefix_v751 import plan

HERE=Path(__file__).resolve().parent


def fixture(root):
    d=root/'nWiiRuntime/include/undercover';d.mkdir(parents=True)
    for name in ('v813_private_callback_time.h','wii_callback_time_v810.h',
                 'v807_private_callback_prefix.h','wii_callback_prefix_v800.h'):
        (d/name).write_text('#pragma once\n')
    private=d/'v958_private_second_ack.h'
    private.write_text('#define UNDERCOVER_V1028_PRIVATE_THIRD_ROUTE 1\n'+a.GATE+
                       a.THIRD_MODE+a.ALARM_MODE+a.CALLBACK_MODE)
    return d,private


class WindowsTimeStage(unittest.TestCase):
    def test_compiled_shared_hooks_preserve_inactive_startup(self):
        # Execute the actual V1106 label rewriter against independently
        # authored labels. Earlier owner/legacy calls must be identical
        # while post-alarm routing is inactive, including their tick/order.
        from prepare_v1106_postalarm_time import patch_label
        from prepare_v1097_after_alarm import (
            ACTIVE, OLD_ACTIVE, OLD_THIRD, CALLBACK, SI,
        )
        pc, word = 0x80004000, 0x60000000
        label = (f'loc_{pc:X}: ;\n    // 0x{pc:08X}: {word:08X}\n'
                 '    ++ctx.inst_count;\n' + SI)
        call = f'undercover::wii::v958::before(ctx,0x{pc:08x}u,0x{word:08x}u,'
        current, guard = '    '+call+'false);\n', '    '+call+'true);\n'
        def conditional(condition):
            return '    if('+condition+') '+current.lstrip()
        legacy = f'    undercover::wii::v813::before(ctx,0x{pc:08x}u,0x{word:08x}u);\n'
        shapes = ['', current, guard]
        shapes += [conditional(prior) for prior in
                   (CALLBACK, OLD_ACTIVE, OLD_ACTIVE+'||'+CALLBACK, OLD_THIRD)]
        shapes += [conditional(prior)+'    else '+guard.lstrip()
                   for prior in (OLD_ACTIVE, OLD_THIRD)]
        shapes += [conditional(OLD_THIRD)+conditional(CALLBACK)]
        source = r'''
#include <vector>
struct CPUContext {
    unsigned inst_count=0;
    bool postalarm=false;
    unsigned prior=0;
    std::vector<unsigned> events;
    void si_instruction_boundary() { events.push_back(10+inst_count); }
};
static CPUContext* live;
namespace undercover::wii::v958 {
bool third_postalarm_active() { return live->postalarm; }
bool third_alarm_active() { return live->prior==1; }
bool third_active() { return live->prior==2; }
bool callback_active() { return live->prior==3; }
void before(CPUContext& c,unsigned,unsigned,bool guard) {
    c.events.push_back((guard?30:20)+c.inst_count);
}
}
namespace undercover::wii::v813 {
void before(CPUContext& c,unsigned,unsigned) {
    c.events.push_back(40+c.inst_count);
}
}
using Hook=void(*)(CPUContext&);
bool check(Hook original,Hook patched,bool active,unsigned prior) {
    CPUContext a,b; a.prior=b.prior=prior;
    b.postalarm=active;
    live=&a; original(a);
    live=&b; patched(b);
    if(a.inst_count!=1 || b.inst_count!=1) return false;
    if(!active) return a.events==b.events;
    // Exactly one SI boundary and one non-guard live owner, no legacy call.
    return b.events==std::vector<unsigned>{11,21};
}
'''
        pairs = []
        for index, shape in enumerate(shapes):
            original = label+shape+legacy
            patched = patch_label(original, pc, word)
            for name, body in ((f'old_{index}', original), (f'new_{index}', patched)):
                source += f'void {name}(CPUContext& ctx) {{\n'+body+'}\n'
            pairs.append(f'{{old_{index},new_{index}}}')
        # Deliberately broken variants prove the behavioral checks detect
        # an extra instruction tick and an unsuppressed legacy observer.
        good = patch_label(label+current+legacy, pc, word)
        extra_tick = good.replace('++ctx.inst_count;', '++ctx.inst_count; ++ctx.inst_count;')
        extra_legacy = good.replace('if(!'+ACTIVE+') { ', '{ ')
        for name, body in (('extra_tick', extra_tick), ('extra_legacy', extra_legacy)):
            source += f'void {name}(CPUContext& ctx) {{\n'+body+'}\n'
        source += '\nint main() {\nHook pairs[][2] = {'+','.join(pairs)+r'''};
    for(auto& p:pairs) for(unsigned prior=0;prior<4;++prior)
        for(bool active:{false,true})
            if(!check(p[0],p[1],active,prior)) return 1;
    if(check(old_1,extra_tick,false,0)) return 2;
    if(check(old_1,extra_legacy,true,0)) return 3;
    return 0;
}
'''
        with TemporaryDirectory() as td:
            root=Path(td)
            (root/'hooks.cpp').write_text(source,encoding='utf-8')
            (root/'CMakeLists.txt').write_text(
                'cmake_minimum_required(VERSION 3.20)\n'
                'project(SharedTimeHooks LANGUAGES CXX)\n'
                'set(CMAKE_CXX_STANDARD 17)\n'
                'add_executable(hooks hooks.cpp)\n',encoding='utf-8')
            args=['cmake','-S',str(root),'-B',str(root/'build')]
            if os.name=='nt':
                args+=['-G','Visual Studio 17 2022','-A','x64']
            for cmd in (args, ['cmake','--build',str(root/'build'),'--config','Release']):
                result=subprocess.run(cmd,capture_output=True,timeout=120)
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            exe=root/'build'/('Release/hooks.exe' if os.name=='nt' else 'hooks')
            result=subprocess.run([exe],capture_output=True,timeout=15)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_predecessor_installer_owns_original_v813_identity(self):
        plan_=plan('os-si-handler-time',False,False,False,handler_return=True)
        for stage in (
            ('callback_prefix_observer','prepare_v807_callback_prefix.py'),
            ('callback_time_observer','prepare_v813_callback_time.py')):
            self.assertIn(stage,plan_.observers)
        self.assertLess(plan_.observers.index(('callback_prefix_observer','prepare_v807_callback_prefix.py')),
                        plan_.observers.index(('callback_time_observer','prepare_v813_callback_time.py')))
        import prepare_v1106_postalarm_time
        source=inspect.getsource(prepare_v1106_postalarm_time.install)
        for required in ('verify_resume','verify_direct','audit_native','prefix_render',
                         'time_header','postalarm time geometry'):
            self.assertIn(required,source)

    def test_time_header_must_be_preinstalled(self):
        with TemporaryDirectory() as td:
            root=Path(td);d,_=fixture(root)
            with patch.object(a,'preflight_callback',return_value=None):
                a.preflight(root,HERE)
                for name in ('v813_private_callback_time.h','wii_callback_time_v810.h'):
                    p=d/name;p.unlink()
                    with self.assertRaisesRegex(ValueError,'Windows V1403 time predecessor'):
                        a.preflight(root,HERE)
                    p.write_text('#pragma once\n')

    def test_exact_v1402_then_v1106_and_negative_macro_modes(self):
        with TemporaryDirectory() as td:
            root=Path(td);_,private=fixture(root);order=[]
            with (patch.object(a,'preflight',return_value=None),
                  patch.object(a,'install_callback',side_effect=lambda *args:order.append('V1402')),
                  patch.object(a,'install_time',side_effect=lambda *args:(order.append('V1106'),a.validate_callback(root)))):
                a.install(b'dol',b'elf',root,HERE)
            self.assertEqual(order,['V1402','V1106'])
            baseline=private.read_text()
            for variant in (
                baseline.replace(a.THIRD_MODE,''),
                baseline.replace(a.ALARM_MODE,''),
                baseline.replace(a.CALLBACK_MODE,''),
                baseline.replace(a.GATE,''),
                baseline+a.TIME_MODE):
                private.write_text(variant)
                with self.assertRaisesRegex(ValueError,'Windows V1403 private identity'):
                    a.validate_callback(root)
            private.write_text(baseline)
            a.validate_callback(root)

    def test_redact_and_reject_nonowner_source(self):
        self.assertEqual(a.public_reason(ValueError('guest PC 0x80000000')),'other')
        self.assertEqual(a.public_reason(ValueError('postalarm time identity')),
                         'postalarm_time_identity')
        with TemporaryDirectory() as td:
            root=Path(td);fixture(root)
            with self.assertRaisesRegex(ValueError,'Windows V1403 original input size'):
                a.install('untrusted',b'elf',root,HERE)


if __name__=='__main__':
    unittest.main()
