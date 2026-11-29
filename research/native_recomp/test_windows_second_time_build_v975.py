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
        self.assertLess(src.index("if owner_native_second_time:\n            row,ok=inspect_second_time("),
                        src.index("elif owner_native_post_ack:\n            row,ok=inspect_post_ack("))
        self.assertIn("from windows_second_time_v975 import diagnostic as handler_time_diagnostic",src)

    def test_no_predecessor_flags_or_forged_execution(self):
        src=(HERE/'windows_full_build_v426.py').read_text(encoding='utf-8')
        self.assertIn("p.add_argument('--owner-native-second-time'",src)
        self.assertIn('a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time)',src)
        self.assertNotIn("run_stage('second_time_observer'",src.split(
            "if owner_native_second_time:",1)[0])
        for file in ('wii-v949-windows-original-second-vector.yml',
                     'wii-v954-windows-original-dispatch.yml',
                     'wii-v960-windows-original-second-ack.yml',
                     'wii-v970-windows-original-post-ack.yml',
                     'wii-windows-si-continuous.yml'):
            workflow=(HERE.parent.parent/'.github/workflows'/file).read_text(encoding='utf-8')
            with self.subTest(file=file):
                self.assertNotIn('--owner-native-second-time',workflow)

if __name__=='__main__':
    unittest.main()
