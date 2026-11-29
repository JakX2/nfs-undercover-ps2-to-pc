#!/usr/bin/env python3
"""Windows V960 ACK opt-in full-image source and predecessor-isolation contract."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build

HERE=Path(__file__).resolve().parent

class WindowsSecondAckBuild(unittest.TestCase):
    def test_strict_mode_and_chained_audit(self):
        src=inspect.getsource(build)
        self.assertIn('owner_native_second_ack=False',str(inspect.signature(build)))
        self.assertIn('not owner_native_second_dispatch or owner_progression_matrix or',src)
        self.assertIn("raise BuildError('second_ack_scope')",src)
        self.assertIn("run_stage('second_ack_observer',",src)
        self.assertIn("'prepare_windows_second_ack_v960.py'",src)
        self.assertIn("env['UNDERCOVER_V958_SECOND_ACK']='1'",src)
        stages=("native_rfi_observer","second_vector_observer",
                "second_dispatch_observer","second_ack_observer",
                "external_translation_audit","native_build")
        points=[src.index("run_stage('"+x+"',") for x in stages]
        self.assertEqual(points,sorted(points))
        self.assertIn("row,ok=inspect_second_ack(raw,rc,launch_status['expired'])",src)
        self.assertLess(src.index('if owner_native_second_ack:\n            row,ok=inspect_second_ack('),
                        src.index('elif owner_native_second_dispatch:\n            row,ok=inspect_second_dispatch('))
        self.assertIn("from windows_second_ack_v960 import diagnostic as handler_time_diagnostic",src)

    def test_existing_modes_unchanged_and_cli_complete(self):
        script=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn("p.add_argument('--owner-native-second-ack'",script)
        self.assertIn("a.owner_native_second_dispatch,a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)",script)
        for workflow in ('wii-v949-windows-original-second-vector.yml',
                         'wii-v954-windows-original-dispatch.yml',
                         'wii-windows-si-continuous.yml'):
            content=(HERE.parent.parent/'.github/workflows'/workflow).read_text()
            with self.subTest(workflow=workflow):
                self.assertNotIn('--owner-native-second-ack',content)
        new=(HERE.parent.parent/'.github/workflows/wii-v960-windows-original-second-ack.yml').read_text()
        self.assertIn('--owner-native-rfi --owner-native-second-vector --owner-native-second-dispatch --owner-native-second-ack',new)
        self.assertIn('WII_ORIGINAL_DOL_ID',new)
        self.assertIn('WII_ORIGINAL_ELF_ID',new)
        self.assertIn('Remove original inputs and generated code',new)
        self.assertNotIn('upload-artifact',new)
        self.assertIn('cancel-in-progress: false',new)
        self.assertIn('needs: source-gates',new)
        self.assertIn("contains(github.event.head_commit.message, '[v960-owner-run]')",new)
        self.assertIn("vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",new)
        self.assertIn("github.event_name == 'push'",new)
        self.assertIn('if: always()',new)
        self.assertIn('V960_WINDOWS_ACK_ROUTE installed=0 reason=[a-z0-9_]{1,64}',new)

if __name__=='__main__':
    unittest.main()
