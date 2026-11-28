#!/usr/bin/env python3
"""Original-free Windows native RFI adapter: fail-closed routing seams."""
import unittest
import inspect
from pathlib import Path
from prepare_windows_native_rfi_v926 import patch_return,patch_entry,patch_label
from prepare_windows_rfi_context_bridge import patch_handler,patch_external
from prepare_v667_si_dispatch import patch_binding as patch_dispatcher
from prepare_v922_windows_scheduler_entry import patch_binding as patch_scheduler_entry,patch_post_handler_observers
from prepare_v923_windows_scheduler_return import patch_binding as patch_scheduler_return
from prepare_v924_windows_reschedule_entry import patch_binding as patch_reschedule_entry
from prepare_v925_windows_reschedule_return import patch_binding as patch_reschedule_return

HERE=Path(__file__).resolve().parent
BASE='''#include "v920_private_handler_resume.h"
inline thread_local bool scheduler_handoff=false;
template<class C>void dispatcher_resume(C& c,uint32_t pc,uint32_t w){
    std::cout<<"V920_HANDLER_RETURN original_blr=1 original_dispatcher=1 abi=1 outer_tick=1 follow_held=1 dispatcher_instruction_executed=0 rfi_return=0 boot_verified=0"<<std::endl;
    std::_Exit(0);
}'''

class WindowsNativeRfi(unittest.TestCase):
    def binding(self):
        # Actual installer composition order from full-image Windows runner.
        s=patch_scheduler_entry(BASE)
        s=patch_scheduler_return(s)
        s=patch_reschedule_entry(s)
        s=patch_reschedule_return(s)
        s=patch_handler(s)
        return s

    def test_original_windows_builder_never_installs_rfi_in_earlier_modes(self):
        from windows_full_build_v426 import build
        source=inspect.getsource(build)
        self.assertIn("if owner_native_rfi and",source)
        self.assertIn("raise BuildError('native_rfi_scope')",source)
        self.assertIn("if owner_native_rfi:",source)
        self.assertIn("run_stage('native_rfi_observer',",source)
        self.assertIn("UNDERCOVER_V751_CAPTURE='1'",source)
        self.assertIn("UNDERCOVER_V926_WINDOWS_RFI='1'",source)
        self.assertIn("UNDERCOVER_V932_PENDING_RFI='1'",source)
        self.assertIn("row,ok=inspect_native_rfi",source)
        self.assertLess(source.index("run_stage('rfi_context_bridge',"),
                        source.index("run_stage('native_rfi_observer',"))
        self.assertLess(source.index("run_stage('native_rfi_observer',"),
                        source.index("run_stage('external_translation_audit'"))

    def test_handler_join_before_original_rfi_route(self):
        s=patch_return(self.binding())
        self.assertIn('UNDERCOVER_V926_WINDOWS_RFI',s)
        self.assertIn('if(windows_context_bridge_enabled())',s)
        self.assertIn('!v921::join.captured()',s)
        self.assertIn('v922::begin(c,pc,w);',s)
        self.assertLess(s.index('v922::begin(c,pc,w);'),
                        s.index('scheduler_handoff=true;',s.index('if(windows_rfi_enabled()){')))
        self.assertLess(s.index('WINDOWS_RFI_CONTEXT_JOIN'),s.index('if(windows_rfi_enabled()){'))
        self.assertLess(s.index('if(windows_rfi_enabled()){'),
                        s.index('if(scheduler_enabled()){scheduler_start(c,pc,w);return;}'))
        self.assertEqual(s.count('#include "wii_live_irq_return_binding_v922.h"'),1)
        with self.assertRaises(ValueError):patch_return(s)


    def test_full_handler_scheduler_rfi_source_integration(self):
        from prepare_v919_handler_epilogue import patch_binding as epilogue
        from prepare_v920_handler_return import patch_binding as handler_return
        source=(HERE/'wii_handler_suffix_binding_v868.h').read_text(encoding='utf-8')
        s=patch_scheduler_entry(handler_return(epilogue(source)))
        s=patch_post_handler_observers(s)
        s=patch_scheduler_return(s)
        s=patch_reschedule_entry(s)
        s=patch_reschedule_return(s)
        s=patch_handler(s)
        result=patch_return(s)
        self.assertEqual(result.count('inline thread_local bool scheduler_handoff=false;'),1)
        self.assertEqual(result.count('scheduler_handoff=true;'),2)
        self.assertIn('scheduler_pending=true;scheduler_handoff=true;',result)
        self.assertIn('v922::begin(c,pc,w);',result)
        self.assertLess(result.index('v922::begin(c,pc,w);'),
                        result.index('scheduler_handoff=true;',result.index('if(windows_rfi_enabled()){')))
        self.assertIn('if(scheduler_handoff){',result)
        self.assertIn('if(v726::witness.stage()!=5u||!v850::held(c))reject(6);',result)
        self.assertIn('if(v726::witness.stage()!=5u||!scheduler_held_after_tick(c))reject(5);',result)
        with self.assertRaises(ValueError):
            patch_return(s.replace('inline thread_local bool scheduler_handoff=false;',''))
        with self.assertRaises(ValueError):
            patch_return(result)

    def test_unjoined_or_unverified_windows_binding_refused(self):
        s=self.binding()
        for bad in (s.replace('WINDOWS_RFI_CONTEXT_JOIN','FORGED_CONTEXT_JOIN'),
                    s.replace('if(scheduler_enabled()){scheduler_start(c,pc,w);return;}',''),
                    s.replace('#include "wii_saved_context_join_v921.h"',''),
                    s.replace('template<class C>void dispatcher_resume','template<class C>void wrong')):
            with self.subTest(bad=bad[-80:]),self.assertRaises(ValueError):
                patch_return(bad)

    def test_original_external_poll_and_dispatch_entry_precedence(self):
        old=(HERE/'wii_external_entry_binding_v663.h').read_text(encoding='utf-8')
        current=patch_external(patch_dispatcher(old))
        new=patch_entry(current)
        self.assertLess(new.index('v922::poll(c)'),new.index('v667::poll(c)'))
        self.assertLess(new.index('v922::observe(a,c)'),new.index('v667::observe(a,c)'))
        self.assertIn('v921::join.attach(c,capture.witness()',new)
        self.assertEqual(new.count('wii_live_irq_return_binding_v922.h'),1)
        with self.assertRaises(ValueError):patch_entry(new)

    def test_genuine_windows_pre_tick_hooks_are_preserved_around_rfi_witness(self):
        pc=0x80010000;word=0x60000000
        label=f'loc_{pc:X}: ;\n    // 0x{pc:08X}: {word:08X}\n'
        tick='    ++ctx.inst_count;\n'
        si='    ctx.si_instruction_boundary();\n'
        expected=('scheduler_trace','scheduler_return_trace',
                  'resched_trace','resched_return_trace')
        for name in expected:
            pre=f'    (void)undercover::wii::v868::{name}(0x{pc:08x}u,ctx);\n'
            out=patch_label(label+pre+tick+si,pc,word,trace=name)
            self.assertLess(out.index(pre),out.index(tick))
            self.assertLess(out.index(tick),out.index(si))
            self.assertLess(out.index(si),out.index('v922::before('))
            self.assertEqual(out.count(pre),1)
            with self.assertRaises(ValueError):
                patch_label(out,pc,word,trace=name)
            with self.assertRaises(ValueError):
                patch_label(label+pre+pre+tick+si,pc,word,trace=name)
            with self.assertRaises(ValueError):
                patch_label(label+pre+tick+si,pc,word,trace='wrong')
            with self.assertRaises(ValueError):
                patch_label(label+pre+tick+si,pc,word,trace=name,resume=True)
        with self.assertRaises(ValueError):
            patch_label(label+tick+si,pc,word,trace='scheduler_trace')

    def test_direct_second_vector_host_dispatch_preserves_validation(self):
        header=(HERE/"wii_live_irq_return_binding_v922.h").read_text()
        begin=header.index("template<class C>void observe(uint32_t pc,C& c){")
        end=header.index("    if(route.stage()==4u){",begin)
        branch=header[begin:end]
        self.assertIn("if(reentry.stage()==1u){",branch)
        self.assertIn("route.stage()!=3u||!pending_enabled()",branch)
        self.assertIn("!reentry.outer_poll(c,cause(),mask(),v850::held(c))",branch)
        self.assertEqual(branch.count("reentry.outer_poll("),1)
        self.assertEqual(branch.count("reentry.vector_entry("),1)
        self.assertLess(branch.index("reentry.outer_poll("),branch.index("advance(c,true,true)"))
        self.assertLess(branch.index("advance(c,true,true)"),branch.index("reentry.vector_entry("))
        self.assertIn("V932_REENTRY_POLL same_tick=1 no_guest_instruction=1",branch)
        self.assertNotIn("++c.inst_count",branch)
        advance=header[header.index("template<class C>bool advance("):
                       header.index("template<class C>void begin(")]
        self.assertIn("route.stage()!=3u||reentry.stage()!=2u",advance)
        self.assertIn("second_vector?v861::device.held()",advance)
        self.assertIn("v861::device.observe_dispatch(c.inst_count)",advance)
        self.assertLess(advance.index("second_vector?v861::device.held()"),
                        advance.index("v861::device.observe_dispatch(c.inst_count)"))
        self.assertNotIn("++ctx.inst_count",branch)
    def test_authenticated_guest_label_never_skips_original_instruction(self):
        pc=0x80010000;word=0x60000000
        label=f'loc_{pc:X}: ;\n    // 0x{pc:08X}: {word:08X}\n    ++ctx.inst_count;\n'
        si='    ctx.si_instruction_boundary();\n'
        result=patch_label(label+si,pc,word)
        self.assertLess(result.index('++ctx.inst_count;'),result.index(si))
        self.assertLess(result.index(si),result.index('v922::before('))
        self.assertEqual(result.count('v922::before('),1)
        with self.assertRaises(ValueError):patch_label(label,pc,word)

if __name__=='__main__':unittest.main()
