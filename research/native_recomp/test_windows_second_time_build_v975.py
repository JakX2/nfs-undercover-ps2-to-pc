#!/usr/bin/env python3
"""V975 owner-original Windows native second time return opt-in and isolation."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build

HERE=Path(__file__).resolve().parent

class WindowsSecondTimeBuild(unittest.TestCase):
    def test_strict_original_scope_and_monotonic_builder_stages(self):
        src=inspect.getsource(build)
        self.assertIn('owner_native_second_time=False',str(inspect.signature(build)))
        self.assertIn('not owner_native_post_ack or owner_progression_matrix or',src)
        self.assertIn("raise BuildError('second_time_scope')",src)
        stages=("native_rfi_observer","second_vector_observer",
                "second_dispatch_observer","second_ack_observer",
                "second_time_observer","external_translation_audit","native_build")
        points=[src.index("run_stage('"+name+"',") for name in stages]
        self.assertEqual(points,sorted(points))
        self.assertIn("'prepare_windows_second_time_v975.py'",src)
        self.assertIn("env['UNDERCOVER_V975_SECOND_TIME']='1'",src)
        self.assertIn("env['UNDERCOVER_V967_POST_ACK']='1'",src)
        self.assertIn("env['UNDERCOVER_V958_SECOND_ACK']='1'",src)
        self.assertLess(src.index("env['UNDERCOVER_V967_POST_ACK']='1'"),
                        src.index("env['UNDERCOVER_V975_SECOND_TIME']='1'"))
        self.assertLess(src.index("elif owner_native_second_time:\n            row,ok=inspect_second_time("),
                        src.index("elif owner_native_post_ack:\n            row,ok=inspect_post_ack("))
        self.assertIn("from windows_second_time_v975 import diagnostic as handler_time_diagnostic",src)

    def test_no_predecessor_flags_or_forged_execution(self):
        src=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn("p.add_argument('--owner-native-second-time'",src)
        self.assertIn('a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)',src)
        self.assertNotIn("run_stage('second_time_observer'",src.split(
            "elif owner_native_second_time:",1)[0])
        for file in ('wii-v949-windows-original-second-vector.yml',
                     'wii-v954-windows-original-dispatch.yml',
                     'wii-v960-windows-original-second-ack.yml',
                     'wii-v970-windows-original-post-ack.yml',
                     'wii-windows-si-continuous.yml'):
            workflow=(HERE.parent.parent/'.github/workflows'/file).read_text(encoding='utf-8')
            with self.subTest(file=file):
                self.assertNotIn('--owner-native-second-time',workflow)

    def test_nested_completion_is_required_before_later_time_witness(self):
        # Both authentic V975 and V981 owner modes select the same seven-edge
        # route. The handler's separate time return must never hide an early
        # post-ACK return that skipped its three Wii OS leaves.
        header=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        self.assertIn('const bool verify_nested=post_helper_leaves_enabled()||time_enabled();',header)
        self.assertIn('calls.edge_mask()!=0x77u||calls.msr_mask()!=0x03u',header)
        self.assertIn('calls.edge_visits(4u+i)==time_leaf_baseline[i]+1u',header)
        self.assertIn('calls.msr_visits(i)==time_msr_baseline[i]+1u',header)
        # The shared-success branch introduced line wrapping around the
        # unchanged legacy counts; formatting is not a runtime contract.
        self.assertIn('calls.entries()!=6u||calls.returns()!=6u||calls.msr_writes()!=2u',
                      ''.join(header.split()))
        self.assertIn('reject(9);',header)
        probe=(HERE/'test_second_frontier_mmio_v984.cpp').read_text(encoding='utf-8')
        self.assertIn('mode!="post-time-skip-leaves"',probe)
        flow=(HERE.parent.parent/'.github/workflows/wii-v984-msvc-composed-second-frontier.yml').read_text(encoding='utf-8')
        self.assertIn('V975_MSVC_SKIP_NESTED mode=$mode refused=1',flow)

    def test_authentic_v970_windows_public_counts_are_valid_v975_predecessor(self):
        # Original Windows owner run 46255546507 passed at V970 with the
        # exact public numbers below. The V975 suffix is synthetic here:
        # only a separately authenticated owner run can establish V975.
        from test_windows_second_time_v975 import sample as time_sample
        from test_windows_second_ack_v960 import RESULT as ack_fixture
        from test_windows_post_ack_v970 import RESULT as post_fixture
        from windows_second_time_v975 import inspect as verify_time
        ack_actual=ack_fixture.replace(
            b'visits=152 reads=2 writes=1',
            b'visits=48 reads=3 writes=1',
        )
        post_actual=post_fixture.replace(
            b'visits=11 handler_instruction_executed=0',
            b'visits=130 handler_instruction_executed=0',
        )
        self.assertNotEqual(ack_fixture,ack_actual)
        self.assertNotEqual(post_fixture,post_actual)
        candidate=time_sample().replace(
            ack_fixture,ack_actual).replace(post_fixture,post_actual)
        row,ok=verify_time(candidate,0)
        self.assertTrue(ok,row)
        self.assertIn('v970_prefix_valid=1 original_time_return=1',row)
        self.assertIn('original_leaves=3 unchanged_msr=2',row)
        self.assertFalse(verify_time(candidate.replace(
            b'visits=130 handler_instruction_executed=0',
            b'visits=0 handler_instruction_executed=0'),0)[1])
        self.assertFalse(verify_time(candidate.replace(
            b'visits=48 reads=3 writes=1',
            b'visits=48 reads=0 writes=1'),0)[1])

    def test_owner_original_workflow_is_private_and_strictly_opt_in(self):
        workflow=(HERE.parent.parent/'.github/workflows/wii-v975-windows-original-time.yml').read_text(encoding='utf-8')
        self.assertIn('  workflow_dispatch:',workflow)
        self.assertIn('  push:',workflow)
        self.assertIn('needs: source-gates',workflow)
        self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",workflow)
        self.assertIn("github.event_name == 'push'",workflow)
        self.assertIn("contains(github.event.head_commit.message, '[v975-owner-run]')",workflow)
        self.assertIn('--owner-native-rfi --owner-native-second-vector --owner-native-second-dispatch --owner-native-second-ack --owner-native-post-ack --owner-native-second-time',workflow)
        self.assertIn('WII_ORIGINAL_DOL_ID',workflow)
        self.assertIn('WII_ORIGINAL_ELF_ID',workflow)
        self.assertIn('V975_WINDOWS_SECOND_TIME_ROUTE installed=0 reason=',workflow)
        self.assertIn('Remove original inputs and generated code',workflow)
        self.assertIn('if: always()',workflow)
        self.assertIn('cancel-in-progress: false',workflow)
        self.assertNotIn('upload-artifact',workflow)

if __name__=='__main__':
    unittest.main()
