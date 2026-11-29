#!/usr/bin/env python3
"""V984 existing synthetic complete time/frontier staged for native MSVC."""
import tempfile
import unittest
from pathlib import Path
from prepare_windows_v984_msvc_composed import (
    HERE,PROBE,EXPECT,PREDECESSOR,stage,
)
from prepare_windows_composed_ack_v971 import CMAKE

class WindowsSyntheticFullFrontier(unittest.TestCase):
    def test_exact_gcc_proven_public_fixture_and_exclusive_si_binding(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'fresh'
            count=stage(dest)
            self.assertGreaterEqual(count,30)
            self.assertEqual((dest/'v958_private_second_ack.h').read_bytes(),
                             (HERE/EXPECT).read_bytes())
            self.assertEqual((dest/'probe.cpp').read_bytes(),
                             (HERE/PROBE).read_bytes())
            self.assertEqual((dest/'CMakeLists.txt').read_text(encoding='utf-8'),CMAKE)
            si=(dest/'wii_si_binding_v512.h').read_text(encoding='utf-8')
            self.assertEqual(si.count('v958::ack.read(active_->controller_,off,value)'),1)
            self.assertEqual(si.count('v958::ack.write(active_->controller_,*off,value)'),1)
            self.assertEqual(si.count('handoff_second_ack(v958::ack'),1)
            self.assertIn('inline thread_local PostAckTransferDevice si_transfer_device{};',
                          (dest/'wii_postack_transfer_device_v771.h').read_text())
            self.assertNotIn('NfsMWRelease',(dest/'probe.cpp').read_text())
            with self.assertRaises(ValueError):
                stage(dest)

    def test_v970_stage_four_refusal_cases_remain_bounded_and_syntactically_complete(self):
        workflow=(HERE.parent.parent/'.github/workflows/wii-v984-msvc-composed-second-frontier.yml').read_text(encoding='utf-8')
        cpp=(HERE/'test_second_frontier_mmio_v984.cpp').read_text(encoding='utf-8')
        self.assertIn('mode=="guard-postack"',cpp)
        self.assertIn('mode=="frame-postack"',cpp)
        self.assertIn('if(mode=="frame-postack")c.mmu.words[v958::context+124]^=1u;',cpp)
        self.assertIn('visit(H+8,Nop,mode=="guard-postack");',cpp)
        self.assertEqual(workflow.count("foreach ($case in @('guard-postack','frame-postack'))"),1)
        self.assertEqual(workflow.count('V970_POST_ACK_SEAM_SYNTH mode=$mode case=$case verified=0'),1)
        self.assertEqual(workflow.count('V970_POST_ACK_SEAM_SYNTH mode=$mode case=$case verified=1'),1)
        self.assertIn("saved_frame=1 depth=[0-8] visits=[0-9]{1,4} boot_verified=0$'",workflow)
        self.assertIn("saved_frame=0 depth=[0-8] visits=[0-9]{1,4} boot_verified=0$'",workflow)
        self.assertIn("call_reason=0 visits=[0-9]{1,4}$') {",workflow)
        self.assertEqual(workflow.count('Remove-Item Env:UNDERCOVER_V970_POST_ACK_SEAM'),1)
        self.assertTrue(workflow.rstrip().endswith('exit 0'))

    def test_v970_native_time_leaf_path_reuses_original_genuine_seven_edges(self):
        cpp=(HERE/'test_second_frontier_mmio_v984.cpp').read_text(encoding='utf-8')
        hdr=(HERE/'synthetic_second_frontier_expectations_v984.h').read_text(encoding='utf-8')
        flow=(HERE.parent.parent/'.github/workflows/wii-v984-msvc-composed-second-frontier.yml').read_text(encoding='utf-8')
        self.assertIn('if(complete_post_helper){',cpp)
        self.assertIn('v958::post_helper_leaves_enabled()&&!v958::time_enabled()',cpp)
        self.assertIn('visit(Completion+16,bl(Completion+16,Nested));',cpp)
        self.assertIn('visit(Nested,bl(Nested,Disable));',cpp)
        self.assertIn('visit(Nested+4,bl(Nested+4,Time));',cpp)
        self.assertIn('visit(Nested+8,bl(Nested+8,Restore));',cpp)
        self.assertIn('visit(H+8,Nop);',cpp)
        self.assertIn('{0x80004200u,0x8000421cu}',hdr)
        self.assertIn('UNDERCOVER_V970_POST_HELPER_LEAVES',flow)
        self.assertIn('V970_MSVC_POST_HELPERS mode=$mode verified=1 original_leaves=3 visits=16 later_time=0 original_execution=0',flow)
        self.assertIn('V967_POST_ACK_RESULT original_helper_return=1 saved_fields=38 token_preserved=1 visits=16 handler_instruction_executed=0 boot_verified=0',flow)
        self.assertEqual(flow.count('@(& $exe post-helper-leaves 2>&1)'),1)
        self.assertIn('if(complete_post_helper){',cpp)
        self.assertIn('need(v958::time_enabled()&&v958::post_seen&&v958::ack.postack_held());',cpp)
        self.assertEqual(flow.count('@(& $exe post-then-time 2>&1)'),1)
        self.assertIn('V975_MSVC_CONTINUOUS mode=$mode verified=1 post_leaves=3 later_time=1 time_leaves=3 original_execution=0',flow)
        self.assertIn('$lines[1] -ne $postWithLeaves -or $lines[2] -ne $time',flow)
        self.assertIn('if(mode=="post-then-time"||mode=="post-then-time-frontier"||',cpp)
        self.assertIn('mode=="post-time-repeat-restore"){',cpp)
        self.assertEqual(flow.count('@(& $exe post-then-time-frontier 2>&1)'),1)
        self.assertIn('V981_MSVC_CONTINUOUS mode=$mode verified=1 post_leaves=3 later_time=1 frontier=1 call_executed=0 original_execution=0',flow)
        self.assertIn('visit(H+20,v958::transfer_branch,true);',cpp)
        self.assertIn('mode!="post-time-skip-leaves"',cpp)
        self.assertIn('mode=="post-helper-repeat-restore"',cpp)
        self.assertIn('v958::calls.edge_mask()==0x67u&&v958::calls.msr_mask()==0x02u',cpp)
        self.assertIn('v958::calls.entries()==6u&&v958::calls.returns()==4u&&',cpp)
        self.assertNotIn('v958::calls.entries()==6u&&v958::calls.returns()==6u&&',cpp)
        self.assertIn('V975_MSVC_SKIP_NESTED mode=$mode refused=1',flow)
        self.assertIn('V975_MSVC_REPEATED_LEAF mode=$mode refused=1',flow)
        self.assertIn('mode=="post-time-repeat-restore"',cpp)
        self.assertIn('v958::calls.edge_visits(4u)==1u',cpp)
        self.assertIn('v958::calls.msr_visits(0u)==1u',cpp)
        self.assertIn('V975_MSVC_LATER_REPEAT mode=$mode refused=1',flow)

    def test_source_only_ci_cancels_superseded_pushes_but_never_owner_original(self):
        workflows=HERE.parent.parent/'.github/workflows'
        for name in ('wii-v958-second-ack-integration.yml',
                     'wii-v984-msvc-composed-second-frontier.yml',
                     'wii-v970-windows-post-ack-source.yml',
                     'wii-v975-windows-second-time-source.yml',
                     'wii-v981-windows-frontier-source.yml'):
            content=(workflows/name).read_text(encoding='utf-8')
            with self.subTest(name=name):
                self.assertIn('concurrency:',content)
                self.assertIn('group: wii-',content)
                self.assertIn('${{ github.ref }}-${{ github.event_name }}',content)
                self.assertIn("cancel-in-progress: ${{ github.event_name == 'push' }}",content)
                self.assertNotIn('WII_ORIGINAL_DOL_ID',content)
                self.assertNotIn('WII_ORIGINAL_ELF_ID',content)
        for name,tag in (
            ('wii-v970-windows-original-post-ack.yml','v970'),
            ('wii-v975-windows-original-time.yml','v975'),
            ('wii-v981-windows-original-frontier.yml','v981'),
        ):
            owner=(workflows/name).read_text(encoding='utf-8')
            with self.subTest(owner=name):
                self.assertIn('cancel-in-progress: false',owner)
                self.assertIn(f"contains(github.event.head_commit.message, '[{tag}-owner-run]')",owner)

    def test_no_missing_host_nested_directory_or_modified_synthetic_sources(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            with self.assertRaises(ValueError):
                stage(root/'new',root/'missing')
            with self.assertRaises(ValueError):
                stage(root/'nested',root)
            with self.assertRaises(ValueError):
                stage(HERE/'new',HERE)
            # Known fixtures are genuine public source, not local owner
            # binary data. A foreign host without them must fail closed.
            foreign=root/'foreign'
            foreign.mkdir()
            for name in (PROBE,EXPECT,PREDECESSOR):
                with self.subTest(missing=name),self.assertRaises(ValueError):
                    stage(root/('bad-'+name),foreign)

if __name__=='__main__':
    unittest.main()
