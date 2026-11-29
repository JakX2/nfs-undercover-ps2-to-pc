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
        self.assertIn("a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time)",script)
        for workflow in ('wii-v949-windows-original-second-vector.yml',
                         'wii-v954-windows-original-dispatch.yml',
                         'wii-v960-windows-original-second-ack.yml',
                         'wii-windows-si-continuous.yml'):
            content=(HERE.parent.parent/'.github/workflows'/workflow).read_text()
            with self.subTest(workflow=workflow):
                self.assertNotIn('--owner-native-post-ack',content)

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
        self.assertIn("native-v970-image/second_ack_observer.log",workflow)
        self.assertIn("if ($rc -ne 0)",workflow)
        self.assertIn('exit $rc',workflow)
        self.assertIn('cancel-in-progress: false',workflow)
        self.assertNotIn('upload-artifact',workflow)

if __name__=='__main__':
    unittest.main()
