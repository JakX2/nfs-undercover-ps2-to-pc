#!/usr/bin/env python3
"""Fail-closed source-only coverage contract for the live SI-to-IOS CI."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FLOW = ROOT / '.github/workflows/wii-windows-live-startup-continuation.yml'
DRIVER = ROOT / 'research/native_recomp/test_v1043_live_third_handoff.py'


class LiveStartupWorkflow(unittest.TestCase):
    def test_trigger_covers_all_shared_native_layers(self):
        flow = FLOW.read_text(encoding='utf-8')
        paths = (
            '.github/workflows/wii-windows-live-startup-continuation.yml',
            'research/native_recomp/test_windows_live_startup_workflow.py',
            'research/native_recomp/test_v1043_live_third_handoff.py',
            'research/native_recomp/test_si_transfer_admission_native.py',
            'research/native_recomp/test_si_transfer_arguments_v981.cpp',
            'research/native_recomp/test_v1054_third_alarm_audit.py',
            'research/native_recomp/test_v997_composed_success_frontier.py',
            'research/native_recomp/test_success_frontier_mmio_v997.cpp',
            'research/native_recomp/synthetic_*.h',
            'research/native_recomp/wii_second_ack_live_v958.h',
            'research/native_recomp/wii_si_*.h',
            'research/native_recomp/wii_post_ack_*.h',
            'research/native_recomp/wii_postack_*.h',
            'research/native_recomp/wii_ipc_*.h',
            'research/native_recomp/wii_stm_*.h',
            'research/native_recomp/wii_open_*.h',
            'research/native_recomp/wii_cold_*.h',
            'research/native_recomp/wii_callback_*.h',
            'research/native_recomp/wii_alarm_*.h',
            'research/native_recomp/wii_handler_*.h',
            'research/native_recomp/wii_bounded_*.h',
            'research/native_recomp/wii_third_*.h',
            'research/native_recomp/wii_held_*.h',
            'research/native_recomp/wii_ack_*.h',
            'research/native_recomp/wii_irq_leaf_finish_v927.h',
            'research/native_recomp/audit_v1041_transfer_abi.py',
            'research/native_recomp/audit_v1045_third_transfer_abi.py',
            'research/native_recomp/audit_v1021_error_frontier.py',
            'research/native_recomp/audit_v1054_third_alarm.py',
            'research/native_recomp/audit_v1221_ack_resume.py',
            'research/native_recomp/audit_v1228_ack_leaf.py',
        )
        for path in paths:
            with self.subTest(path=path):
                self.assertIn("      - '"+path+"'", flow)

    def test_four_native_modes_and_no_private_owner_workflow(self):
        flow = FLOW.read_text(encoding='utf-8')
        for line in (
            'os: [windows-2022, ubuntu-latest]',
            "dispatch: ['0', '1']",
            'NFS_TEST_GUEST_ONLY_DISPATCH: ${{ matrix.dispatch }}',
            'test_windows_live_startup_workflow.py -v',
            'test_v1043_live_third_handoff.py -v',
            'Syntax-check continuation before native C++ compilation',
            'python -m py_compile research/native_recomp/test_v1043_live_third_handoff.py',
            'test_si_transfer_admission_native.py -v',
            'test_v1054_third_alarm_audit.py -v',
            'if ($LASTEXITCODE -ne 0) { exit 1 }',
            'original_execution=0 boot_verified=0',
        ):
            with self.subTest(line=line):
                self.assertIn(line, flow)
        for forbidden in ('owner-original', 'WII_ORIGINAL_DOL_ID',
                          'WII_ORIGINAL_ELF_ID', 'upload-artifact', 'download-artifact'):
            self.assertNotIn(forbidden, flow)

    def test_short_synthetic_alarm_scenarios_do_not_claim_owner_activation(self):
        # Owner EXPECT macros must not affect the mixed short-case probe.
        # A distinct synthetic executable tests the V1403 compile/run
        # activation contract without changing alarm-only expected exits.
        code = DRIVER.read_text(encoding='utf-8')
        flow = FLOW.read_text(encoding='utf-8')
        production = (ROOT / 'research/native_recomp/windows_full_build_v426.py').read_text(encoding='utf-8')
        mixed = code.split("'target_compile_definitions(probe PRIVATE ", 1)[1].split(
            "'target_compile_options(probe PRIVATE ", 1)[0]
        guarded = code.split("'target_compile_definitions(probe_v1403 PRIVATE ", 1)[1].split(
            "'target_compile_options(probe_v1403 PRIVATE ", 1)[0]
        for macro in ('UNDERCOVER_V1402_EXPECT_CALLBACK=1',
                      'UNDERCOVER_V1403_EXPECT_TIME=1'):
            with self.subTest(macro=macro):
                self.assertNotIn(macro, mixed)
                self.assertIn(macro, guarded)
                self.assertIn(macro, production)
                self.assertNotIn(macro, flow)
        self.assertNotIn('UNDERCOVER_V1460_EXPECT_ACK=1', code)
        self.assertIn('UNDERCOVER_V1460_EXPECT_ACK=1', production)
        for marker in ('guarded_exe', "v1403_owner_compile='time'",
                       "v1403_owner_compile='time-fault'",
                       "v1403_owner_compile='callback-inactive'",
                       'V1402_CALLBACK_INACTIVE compiled=1 env=0 boot_verified=0'):
            self.assertIn(marker, code)
        # Native short-case checks continue to prove the alarm return without
        # requesting the later original callback route.
        self.assertIn("for fault in ('','-word','-frame','-target'", code)
        self.assertIn("UNDERCOVER_V1095_AFTER_ALARM", code)

    def test_missing_compiler_cannot_be_reported_as_success(self):
        code = DRIVER.read_text(encoding='utf-8')
        self.assertNotIn('self.skipTest(', code)
        self.assertIn("self.fail('G++ compiler required for native continuation')", code)
        self.assertIn("'-DUNDERCOVER_WII_GUEST_ONLY_DISPATCH='+guest_only", code)
        self.assertIn("'UNDERCOVER_WII_GUEST_ONLY_DISPATCH='+guest_only", code)
        self.assertIn("self.assertIn(guest_only,('0','1'))", code)
        self.assertIn('success-abi-live-', code)
        self.assertIn('UNDERCOVER_V1400_SUCCESS_THIRD', code)
        observer = (ROOT / 'research/native_recomp/wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        self.assertIn('UNDERCOVER_V1400_PRIVATE_SUCCESS_THIRD', observer)
        self.assertIn('!error_frontier_enabled()&&!success_third_enabled()', observer)


if __name__ == '__main__':
    unittest.main()
