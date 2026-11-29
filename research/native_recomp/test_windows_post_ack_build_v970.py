#!/usr/bin/env python3
"""Windows V970 native post-second-ACK opt-in source-isolation contract."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build

HERE=Path(__file__).resolve().parent

class WindowsPostAckBuild(unittest.TestCase):
    def test_strict_separate_mode_and_same_native_image(self):
        src=inspect.getsource(build)
        self.assertIn('owner_native_post_ack=False',str(inspect.signature(build)))
        self.assertIn('not owner_native_second_ack or owner_progression_matrix or',src)
        self.assertIn("raise BuildError('post_ack_scope')",src)
        self.assertIn("env['UNDERCOVER_V967_POST_ACK']='1'",src)
        self.assertIn("env['UNDERCOVER_V970_POST_ACK_SEAM']='1'",src)
        self.assertIn('if not owner_native_second_time:',src)
        self.assertIn("env['UNDERCOVER_V958_SECOND_ACK']='1'",src)
        self.assertIn("run_stage('second_ack_observer',",src)
        self.assertIn("row,ok=inspect_post_ack(raw,rc,launch_status['expired'])",src)
        self.assertLess(src.index('if owner_native_post_ack:\n            row,ok=inspect_post_ack('),
                        src.index('elif owner_native_second_ack:\n            row,ok=inspect_second_ack('))
        self.assertIn("from windows_post_ack_v970 import diagnostic as handler_time_diagnostic",src)
        self.assertLess(src.index("run_stage('second_ack_observer',"),src.index("run_stage('native_build',"))
        # No new ad-hoc owner-original interpreter, separate memory device,
        # synthetic continuation or forged saved CPU frame.
        self.assertNotIn("run_stage('post_ack_observer',",src)

    def test_cli_and_predecessor_lane_isolation(self):
        script=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn("p.add_argument('--owner-native-post-ack'",script)
        self.assertIn("a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)",script)
        for workflow in ('wii-v949-windows-original-second-vector.yml',
                         'wii-v954-windows-original-dispatch.yml',
                         'wii-v960-windows-original-second-ack.yml',
                         'wii-windows-si-continuous.yml'):
            content=(HERE.parent.parent/'.github/workflows'/workflow).read_text()
            with self.subTest(workflow=workflow):
                self.assertNotIn('--owner-native-post-ack',content)

    def test_real_v960_windows_ack_census_is_valid_v970_predecessor(self):
        # Actual, independently verified V960 native Windows observation:
        # only public bounded markers, no private game code or instruction.
        from test_windows_post_ack_v970 import sample
        from test_windows_second_ack_v960 import RESULT as synthetic_ack
        from windows_post_ack_v970 import inspect as verify
        observed=synthetic_ack.replace(
            b'visits=152 reads=2 writes=1',
            b'visits=48 reads=3 writes=1')
        self.assertNotEqual(observed,synthetic_ack)
        candidate=sample().replace(synthetic_ack,observed)
        row,ok=verify(candidate,0)
        self.assertTrue(ok,row)
        self.assertIn('v960_prefix_valid=1 original_helper_return=1',row)
        self.assertFalse(verify(candidate.replace(b'reads=3',b'reads=0'),0)[1])
        self.assertFalse(verify(candidate.replace(b'original_w1c=1',b'original_w1c=0'),0)[1])
        self.assertFalse(verify(candidate.replace(b'token_preserved=1',b'token_preserved=0'),0)[1])

    def test_v970_diagnostic_only_classifies_precheck_failures(self):
        # The authenticated V970 image failed at ACK stage 4, visit 57:
        # no ACK or call-route internal error was reported. Categorize
        # only public booleans. Never bypass the original fail-closed guard.
        h=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        seam='    if(guard||!frame||!frame->saved_integer(c,context).ok()){'
        start=h.index(seam)
        end=h.index('    if(++visits>8192u||',start)
        precheck=h[start:end]
        self.assertIn('if(ack.stage()==4u&&post_enabled())',precheck)
        self.assertIn('std::getenv("UNDERCOVER_V970_POST_ACK_SEAM")',precheck)
        self.assertIn('<<"V970_POST_ACK_SEAM guard="',precheck)
        self.assertIn('<<" saved_frame="',precheck)
        self.assertIn('<<" depth="',precheck)
        self.assertIn('<<" visits="',precheck)
        self.assertIn('<<" boot_verified=0"',precheck)
        self.assertIn('reject(1);',precheck)
        self.assertNotIn('std::cout<<pc',precheck)
        self.assertNotIn('std::cout<<w',precheck)
        self.assertLess(precheck.index('V970_POST_ACK_SEAM guard='),
                        precheck.index('reject(1);'))
        src=inspect.getsource(build)
        self.assertIn("env['UNDERCOVER_V970_POST_ACK_SEAM']='1'",src)
        self.assertIn("if not owner_native_second_time:",src)
        from windows_post_ack_v970 import diagnostic,inspect as verify
        from test_windows_post_ack_v970 import sample
        seamline=(b'V970_POST_ACK_SEAM guard=1 saved_frame=1 '
                  b'depth=2 visits=57 boot_verified=0\n')
        self.assertTrue(diagnostic(seamline.rstrip(b'\n')))
        self.assertFalse(verify(sample().replace(b'V967_POST_ACK_RESULT',
             seamline+b'V967_POST_ACK_RESULT'),0)[1])

    def test_observed_original_v970_stage_four_refusal_is_not_success(self):
        # Public evidence from authenticated native Windows run 46249535715.
        # The original V960 W1C passed; stage-4 visit 57 did not establish
        # the later helper return. Never replace a failure with a synthetic
        # continuation or accept diagnostic classification as proof of boot.
        from test_windows_second_ack_v960 import sample as v960_sample
        from windows_post_ack_v970 import inspect as verify,diagnostic
        invalid=(b'V958_ACK_INVALID kind=1 stage=4 reason=0 '
                 b'call_reason=0 visits=57\n')
        seam=(b'V970_POST_ACK_SEAM guard=1 saved_frame=1 '
              b'depth=2 visits=57 boot_verified=0\n')
        for raw in (v960_sample()+invalid,
                    v960_sample()+seam+invalid):
            with self.subTest(extra=len(raw)):
                result,ok=verify(raw,126)
                self.assertFalse(ok,result)
                self.assertIn('v960_prefix_valid=1',result)
                self.assertIn('original_helper_return=0 saved_fields=0',result)
                self.assertIn('handler_instruction_executed=0 boot_verified=0',result)
        self.assertTrue(diagnostic(invalid.strip()))
        self.assertTrue(diagnostic(seam.strip()))

    def test_v970_native_time_leaf_route_preserves_v989_shared_else(self):
        h=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        shared=h.index('if(shared_enabled()){')
        group=h.index('    {\n#ifdef UNDERCOVER_V975_PRIVATE_TIME',shared)
        shared_else=h.index('    }else\n#endif',shared)
        after=h.index('    frame=&captured;',group)
        self.assertLess(shared_else,group)
        self.assertLess(group,after)
        self.assertEqual(h[shared_else:after].count('if(!calls.begin(c,spans,edges))return false;'),1)
        self.assertIn('if(time_enabled()||post_helper_leaves_enabled())',h[group:after])
        self.assertIn('if(!post_enabled()||!calls.begin(c,time_spans,time_edges,msr_sites))return false;',h[group:after])
        self.assertNotIn('return false;\n#ifdef UNDERCOVER_V989_PRIVATE_SHARED',h[group:after])

    def test_authentic_nested_helper_leaves_are_separately_scoped(self):
        src=inspect.getsource(build)
        self.assertIn("run_stage('post_ack_helper_leaves_observer',",src)
        self.assertIn("env['UNDERCOVER_V970_POST_HELPER_LEAVES']='1'",src)
        self.assertIn("elif owner_native_post_ack:",src)
        self.assertLess(src.index("run_stage('second_ack_observer',"),
                        src.index("run_stage('post_ack_helper_leaves_observer',"))
        self.assertLess(src.index("run_stage('post_ack_helper_leaves_observer',"),
                        src.index("run_stage('external_translation_audit',"))
        self.assertIn("elif owner_native_second_time:",src)
        self.assertIn("'prepare_windows_second_time_v975.py'",src)
        hdr=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        self.assertIn('UNDERCOVER_V970_POST_HELPER_LEAVES',hdr)
        self.assertIn('post_helper_leaves_enabled()&&(!post_enabled()||time_enabled())',hdr)
        self.assertIn('if(time_enabled()||post_helper_leaves_enabled())',hdr)
        self.assertIn('calls.begin(c,time_spans,time_edges,msr_sites)',hdr)
        workflow=(HERE.parent.parent/'.github/workflows/wii-v970-windows-original-post-ack.yml').read_text(encoding='utf-8')
        self.assertIn("foreach ($stage in @('second_ack_observer','post_ack_helper_leaves_observer'))",workflow)
        self.assertIn("V975_WINDOWS_SECOND_TIME_ROUTE installed=0 reason=[a-z0-9_]{1,64}",workflow)
        self.assertIn("'test_prepare_windows_second_time_v975.py'",workflow)
        self.assertIn("'test_v975_second_time.py'",workflow)

    def test_post_ack_original_helper_cannot_skip_verified_nested_leaves(self):
        h=(HERE/'wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        start=h.index('if(ack.stage()==4u&&pc>=spans[0].root')
        terminal=h.index('V967_POST_ACK_RESULT original_helper_return=1',
                         h.index('if(error_completion_enabled()&&ack.no_response_verified())',start))
        proof=h[start:terminal]
        self.assertIn('const bool verify_nested=post_helper_leaves_enabled()||time_enabled();',proof)
        self.assertIn('calls.entries()!=6u',proof)
        self.assertIn('calls.returns()!=6u',proof)
        self.assertIn('calls.msr_writes()!=2u',proof)
        self.assertIn('calls.edge_mask()!=0x77u',proof)
        self.assertIn('calls.msr_mask()!=0x03u',proof)
        self.assertIn('reject(9);',proof)
        self.assertLess(proof.index('calls.entries()!=6u'),
                        proof.index('V967_POST_ACK_RESULT')
                        if 'V967_POST_ACK_RESULT' in proof else len(proof))
        w=(HERE.parent.parent/'.github/workflows/wii-v984-msvc-composed-second-frontier.yml').read_text(encoding='utf-8')
        self.assertIn('$exe post-helper-no-time 2>&1',w)
        self.assertIn('V970_MSVC_SKIP_LEAVES mode=$mode refused=1',w)

    def test_v970_leaves_and_later_v975_time_mode_are_mutually_exclusive(self):
        src=inspect.getsource(build)
        marker="if not owner_native_second_time:"
        self.assertIn(marker,src)
        branch=src.split(marker,1)[1].split("if owner_native_second_time:",1)[0]
        self.assertIn("env['UNDERCOVER_V970_POST_HELPER_LEAVES']='1'",branch)
        self.assertIn("env['UNDERCOVER_V970_POST_ACK_SEAM']='1'",branch)
        self.assertNotIn("UNDERCOVER_V975_SECOND_TIME",branch)
        # Later time and transfer-call modes have distinct opt-in flags,
        # source installers, and original execution audits.
        self.assertIn("env['UNDERCOVER_V975_SECOND_TIME']='1'",src)
        self.assertIn("env['UNDERCOVER_V981_SECOND_FRONTIER']='1'",src)
        self.assertIn("run_stage('second_time_observer',",src)
        self.assertIn("run_stage('second_frontier_observer',",src)

    def test_owner_original_workflow_is_manual_and_private(self):
        workflow=(HERE.parent.parent/'.github/workflows/wii-v970-windows-original-post-ack.yml').read_text(encoding='utf-8')
        self.assertIn('  workflow_dispatch:',workflow)
        self.assertIn("github.event_name == 'workflow_dispatch'",workflow)
        self.assertIn("github.event_name == 'push'",workflow)
        self.assertIn("contains(github.event.head_commit.message, '[v970-owner-run]')",workflow)
        self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",workflow)
        self.assertIn('--owner-native-rfi --owner-native-second-vector --owner-native-second-dispatch --owner-native-second-ack --owner-native-post-ack',workflow)
        self.assertIn('WII_ORIGINAL_DOL_ID',workflow)
        self.assertIn('WII_ORIGINAL_ELF_ID',workflow)
        self.assertIn('Remove original inputs and generated code',workflow)
        self.assertIn('if: always()',workflow)
        self.assertIn("V960_WINDOWS_ACK_ROUTE installed=0 reason=[a-z0-9_]{1,64}",workflow)
        self.assertIn("post_ack_helper_leaves_observer",workflow)
        self.assertIn("if ($rc -ne 0)",workflow)
        self.assertIn('exit $rc',workflow)
        self.assertIn('cancel-in-progress: false',workflow)
        self.assertNotIn('upload-artifact',workflow)

if __name__=='__main__':
    unittest.main()
