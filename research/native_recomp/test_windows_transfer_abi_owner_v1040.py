#!/usr/bin/env python3
"""Original-free V1040 owner original-Windows workflow isolation and safety."""
import unittest
from pathlib import Path
from windows_full_build_v426 import transfer_abi_scope, BuildError

HERE=Path(__file__).resolve().parent
FLOW=HERE.parent.parent/'.github/workflows/wii-v1040-windows-original-abi.yml'


class WindowsTransferAbiOwnerGate(unittest.TestCase):
    def test_explicit_private_workflow_opt_in_and_cleanup(self):
        flow=FLOW.read_text(encoding='utf-8')
        for field in (
            'needs: source-gates',
            "vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'",
            "contains(github.event.head_commit.message, '[v1040-owner-run]')",
            'group: v1040-original-${{ github.ref }}-${{ github.sha }}',
            'cancel-in-progress: false',
            'WII_ORIGINAL_DOL_ID', 'WII_ORIGINAL_ELF_ID',
            '595f176f1d24cc54ff2e8389feed12d7fb553cc2',
            'windows_transfer_abi_full_build_v1040.py',
            'Remove original inputs and generated code', 'if: always()',
            'V981_WINDOWS_FRONTIER_ROUTE installed=0 reason=',
        ):
            self.assertIn(field,flow)
        self.assertNotIn('upload-artifact',flow)

    def test_existing_v981_installer_not_replaced(self):
        full=HERE.joinpath('windows_full_build_v426.py').read_text(encoding='utf-8')
        wrapper=HERE.joinpath('windows_transfer_abi_full_build_v1040.py').read_text(encoding='utf-8')
        for field in (
            'owner_native_transfer_abi=False',
            "run_stage('second_frontier_observer',",
            "UNDERCOVER_V1034_QUEUE_DETAIL='1'",
            "UNDERCOVER_V1040_SIX_ARGS='1'",
            "row,ok=inspect_transfer_abi(raw,rc,launch_status['expired'])",
        ):
            self.assertIn(field,full)
        self.assertIn('owner_native_transfer_abi=True',wrapper)
        self.assertNotIn('owner_native_success_frontier=True',wrapper)
        self.assertNotIn('owner_native_shared_post_ack=True',wrapper)
        source=HERE.joinpath('wii_second_ack_live_v958.h').read_text(encoding='utf-8')
        self.assertIn('V1040_TRANSFER_ABI admission=',source)
        self.assertIn('call_executed=0 boot_verified=0',source)


if __name__=='__main__':
    unittest.main()
