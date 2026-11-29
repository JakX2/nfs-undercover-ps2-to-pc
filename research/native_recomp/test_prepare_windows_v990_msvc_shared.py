#!/usr/bin/env python3
"""Synthetic V990 shared-completion MSVC staging and ownership contract."""
import tempfile
import unittest
from pathlib import Path
from prepare_windows_v990_msvc_shared import (
    HERE, EXPECT, PREDECESSOR, PROBE, stage,
)
from prepare_windows_composed_ack_v971 import CMAKE


class WindowsSyntheticSharedCompletion(unittest.TestCase):
    def test_exact_v990_public_headers_and_composed_si_ownership(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'shared-v990'
            count = stage(out)
            self.assertGreaterEqual(count, 30)
            self.assertEqual((out / 'v958_private_second_ack.h').read_bytes(),
                             (HERE / EXPECT).read_bytes())
            self.assertEqual((out / 'probe.cpp').read_bytes(),
                             (HERE / PROBE).read_bytes())
            self.assertEqual((out / 'CMakeLists.txt').read_text(encoding='utf-8'), CMAKE)
            si = (out / 'wii_si_binding_v512.h').read_text(encoding='utf-8')
            self.assertEqual(si.count('v958::ack.read(active_->controller_,off,value)'), 1)
            self.assertEqual(si.count('v958::ack.write(active_->controller_,*off,value)'), 1)
            self.assertEqual(si.count('handoff_second_ack(v958::ack'), 1)
            self.assertIn('inline thread_local PostAckTransferDevice si_transfer_device{};',
                          (out / 'wii_postack_transfer_device_v771.h').read_text())
            self.assertNotIn('NfsMWRelease', (out / 'probe.cpp').read_text())
            self.assertIn('v958::shared_seen', (out / 'probe.cpp').read_text())
            self.assertIn('array<AckCallEdge,8> shared_edges',
                          (out / 'v958_private_second_ack.h').read_text())
            with self.assertRaises(ValueError):
                stage(out)

    def test_no_untrusted_fixture_root_or_missing_shared_expected_words(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with self.assertRaises(ValueError):
                stage(root / 'missing', root / 'unknown')
            with self.assertRaises(ValueError):
                stage(root / 'nested', root)
            for name in (EXPECT, PREDECESSOR, PROBE):
                foreign = root / ('foreign-' + name)
                foreign.mkdir()
                with self.subTest(missing=name), self.assertRaises(ValueError):
                    stage(root / ('bad-' + name), foreign)

    def test_v993_workflow_compiles_shared_fixture_not_game_source(self):
        flow = (HERE.parent.parent /
                '.github/workflows/wii-v993-windows-original-shared-completion.yml').read_text()
        self.assertIn("prepare_windows_v990_msvc_shared.py", flow)
        self.assertIn('V990_MSVC_SHARED mode=$mode valid=1 original_execution=0', flow)
        self.assertIn('V990_MSVC_REPEAT_LEAF mode=$mode refused=1 original_execution=0', flow)
        self.assertIn('v971_mmio_guest_only v971_mmio_legacy', flow)
        self.assertIn('          exit 0\n  owner-original-windows:', flow)
        self.assertNotIn('upload-artifact', flow)


if __name__ == '__main__':
    unittest.main()
