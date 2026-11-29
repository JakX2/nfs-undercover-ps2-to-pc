#!/usr/bin/env python3
"""Windows V954 dispatcher opt-in source and predecessor-isolation contract."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build

HERE=Path(__file__).resolve().parent

class WindowsSecondDispatcherBuild(unittest.TestCase):
    def test_strict_separate_mode_and_original_execution_auditor(self):
        src=inspect.getsource(build)
        self.assertIn('owner_native_second_dispatch=False',str(inspect.signature(build)))
        self.assertIn('not owner_native_second_vector or owner_progression_matrix or',src)
        self.assertIn("raise BuildError('second_dispatch_scope')",src)
        self.assertIn("run_stage('second_dispatch_observer',",src)
        self.assertIn("'prepare_windows_second_dispatch_v954.py'",src)
        self.assertIn("env['UNDERCOVER_V951_SECOND_DISPATCH']='1'",src)
        self.assertLess(src.index("run_stage('native_rfi_observer',"),
                        src.index("run_stage('second_vector_observer',"))
        self.assertLess(src.index("run_stage('second_vector_observer',"),
                        src.index("run_stage('second_dispatch_observer',"))
        self.assertLess(src.index("run_stage('second_dispatch_observer',"),
                        src.index("run_stage('external_translation_audit',"))
        self.assertIn("row,ok=inspect_second_dispatch(raw,rc,launch_status['expired'])",src)
        self.assertLess(src.index('if owner_native_second_dispatch:\n            row,ok=inspect_second_dispatch('),
                        src.index('elif owner_native_second_vector:\n            row,ok=inspect_second_vector('))
    def test_existing_windows_rfi_and_second_vector_modes_unchanged(self):
        script=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn("p.add_argument('--owner-native-second-dispatch'",script)
        self.assertIn("a.owner_native_second_vector,a.owner_native_second_dispatch,a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)",script)
        predecessor=(HERE.parent.parent/'.github/workflows/wii-v949-windows-original-second-vector.yml').read_text()
        self.assertIn('--owner-native-rfi --owner-native-second-vector',predecessor)
        self.assertNotIn('--owner-native-second-dispatch',predecessor)
        matrix=(HERE.parent.parent/'.github/workflows/wii-windows-si-continuous.yml').read_text()
        self.assertNotIn('--owner-native-second-dispatch',matrix)

if __name__=='__main__':
    unittest.main()
