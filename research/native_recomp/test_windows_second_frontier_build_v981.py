#!/usr/bin/env python3
"""Windows V981 opt-in scope, exact original source composition, and lane isolation."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build

HERE=Path(__file__).resolve().parent

class WindowsSecondFrontierBuild(unittest.TestCase):
    def test_strict_scope_predecessor_and_original_ack_chain(self):
        src=inspect.getsource(build)
        self.assertIn('owner_native_second_frontier=False',str(inspect.signature(build)))
        self.assertIn('not owner_native_second_time or owner_progression_matrix or',src)
        self.assertIn("raise BuildError('second_frontier_scope')",src)
        self.assertIn("run_stage('second_frontier_observer',",src)
        self.assertIn("'prepare_windows_second_frontier_v981.py'",src)
        self.assertIn("env['UNDERCOVER_V981_SECOND_FRONTIER']='1'",src)
        self.assertIn("env['UNDERCOVER_V975_SECOND_TIME']='1'",src)
        self.assertIn("env['UNDERCOVER_V967_POST_ACK']='1'",src)
        self.assertIn("env['UNDERCOVER_V958_SECOND_ACK']='1'",src)
        self.assertIn("row,ok=inspect_second_frontier(raw,rc,launch_status['expired'])",src)
        self.assertLess(src.index("run_stage('second_ack_observer',"),
                        src.index("run_stage('second_frontier_observer',"))
        self.assertLess(src.index("run_stage('second_frontier_observer',"),
                        src.index("run_stage('external_translation_audit',"))
        self.assertLess(src.index("if owner_native_second_frontier:\n            row,ok=inspect_second_frontier("),
                        src.index("elif owner_native_second_time:\n            row,ok=inspect_second_time("))
        self.assertIn("from windows_second_frontier_v981 import diagnostic as handler_time_diagnostic",src)
        self.assertNotIn("run_stage('second_time_observer'",src.split(
            "if owner_native_second_frontier:\n                        # V981",1)[0])

    def test_cli_and_predecessors_remain_isolated(self):
        script=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn("p.add_argument('--owner-native-second-frontier'",script)
        self.assertIn('a.owner_native_second_time,a.owner_native_second_frontier)',script)
        for file in ('wii-v949-windows-original-second-vector.yml',
                     'wii-v954-windows-original-dispatch.yml',
                     'wii-v960-windows-original-second-ack.yml',
                     'wii-v970-windows-original-post-ack.yml',
                     'wii-v975-windows-original-time.yml',
                     'wii-windows-si-continuous.yml'):
            content=(HERE.parent.parent/'.github/workflows'/file).read_text()
            with self.subTest(file=file):
                self.assertNotIn('--owner-native-second-frontier',content)

if __name__=='__main__':
    unittest.main()
