#!/usr/bin/env python3
"""Fail-closed source contract for opt-in original Windows V949 execution."""
import inspect
import unittest
from pathlib import Path
from windows_full_build_v426 import build

HERE=Path(__file__).resolve().parent

class WindowsSecondVectorBuild(unittest.TestCase):
    def test_flag_is_separate_and_requires_native_rfi(self):
        src=inspect.getsource(build)
        self.assertIn("owner_native_second_vector=False",str(inspect.signature(build)))
        self.assertIn("if owner_native_second_vector and (",src)
        self.assertIn("not owner_native_rfi or owner_progression_matrix or",src)
        self.assertIn("raise BuildError('second_vector_scope')",src)
        self.assertIn("if owner_native_rfi and",src)
        self.assertIn("raise BuildError('native_rfi_scope')",src)
        cli=(HERE/"windows_full_build_v426.py").read_text()
        self.assertIn("p.add_argument('--owner-native-second-vector'",cli)
        self.assertIn("a.owner_native_rfi,a.owner_native_second_vector,a.owner_native_second_dispatch,a.owner_native_second_ack,a.owner_native_post_ack,a.owner_native_second_time,a.owner_native_second_frontier)",cli)

    def test_real_v926_before_v949_and_same_native_image(self):
        src=inspect.getsource(build)
        start=src.index("run_stage('native_rfi_observer',")
        second=src.index("run_stage('second_vector_observer',")
        audit=src.index("run_stage('external_translation_audit',")
        native=src.index("run_stage('native_build',")
        self.assertLess(start,second)
        self.assertLess(second,audit)
        self.assertLess(audit,native)
        self.assertIn("'prepare_windows_second_vector_v949.py'",src)
        self.assertIn("if owner_native_second_vector:",src)
        self.assertIn("env['UNDERCOVER_V939_SECOND_VECTOR']='1'",src)
        self.assertLess(src.index("UNDERCOVER_V932_PENDING_RFI='1'"),
                        src.index("env['UNDERCOVER_V939_SECOND_VECTOR']='1'"))
        self.assertIn("row,ok=inspect_second_vector(raw,rc,launch_status['expired'])",src)
        self.assertIn("from windows_second_vector_v949 import diagnostic as handler_time_diagnostic",src)
        self.assertIn("elif owner_native_rfi:",src)
        self.assertLess(src.index("if owner_native_second_vector:\n            row,ok=inspect_second_vector("),
                        src.index("elif owner_native_rfi:\n            row,ok=inspect_native_rfi("))

    def test_active_windows_matrix_remains_isolated(self):
        script=(HERE.parent.parent/'.github/workflows/wii-windows-si-continuous.yml').read_text()
        self.assertIn("--owner-progression-matrix --owner-native-rfi",script)
        self.assertNotIn("--owner-native-second-vector",script)
        self.assertIn("cancel-in-progress: false",script)
        self.assertIn("${{ github.sha }}",script)
        new=(HERE.parent.parent/'.github/workflows/wii-v949-windows-original-second-vector.yml').read_text()
        self.assertIn("--owner-native-rfi --owner-native-second-vector",new)
        self.assertIn("Remove original inputs and generated code",new)
        self.assertIn("if: always()",new)
        self.assertIn("WII_ORIGINAL_DOL_ID",new)
        self.assertIn("WII_ORIGINAL_ELF_ID",new)
        self.assertNotIn("upload-artifact",new)
        self.assertIn("timeout-minutes: 150",new)

if __name__=="__main__":
    unittest.main()
