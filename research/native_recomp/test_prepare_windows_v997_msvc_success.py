#!/usr/bin/env python3
"""V997 original-free native MSVC fixture staging and ownership controls."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from prepare_windows_v997_msvc_success import (
    HERE, EXPECT, PREDECESSOR, PROBE, PRIVATE_PREFIX, stage,
)
from prepare_windows_composed_ack_v971 import CMAKE


class WindowsSyntheticSuccessFrontier(unittest.TestCase):
    def test_exact_v997_fixture_and_production_si_binding(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'v997-msvc'
            count = stage(out)
            self.assertGreaterEqual(count, 30)
            self.assertEqual((out / 'v958_private_second_ack.h').read_bytes(),
                             PRIVATE_PREFIX + (HERE / EXPECT).read_bytes())
            self.assertEqual((out / 'probe.cpp').read_bytes(),
                             (HERE / PROBE).read_bytes())
            self.assertEqual((out / 'CMakeLists.txt').read_text(encoding='utf-8'), CMAKE)
            si = (out / 'wii_si_binding_v512.h').read_text(encoding='utf-8')
            self.assertEqual(si.count('v958::ack.read(active_->controller_,off,value)'), 1)
            self.assertEqual(si.count('v958::ack.write(active_->controller_,*off,value)'), 1)
            self.assertEqual(si.count('handoff_second_ack(v958::ack'), 1)
            self.assertIn('inline thread_local PostAckTransferDevice si_transfer_device{};',
                          (out / 'wii_postack_transfer_device_v771.h').read_text())
            self.assertIn(b'V997_ASSERT', (out / 'probe.cpp').read_bytes())
            self.assertIn(b'UNDERCOVER_V995_PRIVATE_SUCCESS_FRONTIER',
                          (out / 'v958_private_second_ack.h').read_bytes())
            self.assertNotIn(b'NfsMWRelease', (out / 'probe.cpp').read_bytes())
            with self.assertRaises(ValueError):
                stage(out)

    def test_refuse_untrusted_or_missing_source_inputs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with self.assertRaises(ValueError):
                stage(root / 'missing', root / 'not-host')
            with self.assertRaises(ValueError):
                stage(root / 'nested', root)
            for name in (PROBE, EXPECT, PREDECESSOR):
                foreign = root / ('foreign-' + name)
                foreign.mkdir()
                with self.subTest(missing=name), self.assertRaises(ValueError):
                    stage(root / ('bad-' + name), foreign)

    def test_msvc_job_original_free_and_both_dispatch_modes(self):
        flow = (HERE.parent.parent /
                '.github/workflows/wii-v995-windows-success-frontier-source.yml').read_text()
        self.assertIn('prepare_windows_v997_msvc_success.py', flow)
        self.assertIn('v971_mmio_guest_only v971_mmio_legacy', flow)
        self.assertIn('V997_MSVC_SUCCESS mode=$mode valid=1 original_execution=0', flow)
        self.assertIn('V997_MSVC_REFUSAL mode=$mode refused=1 original_execution=0', flow)
        self.assertIn('V997_MSVC_ERROR_BRANCH mode=$mode valid=1 original_execution=0', flow)
        self.assertIn('V997_MSVC_ERROR_REFUSAL mode=$mode refused=1 original_execution=0', flow)
        for mode in ('error-callback', 'error-direct', 'error-callback-short',
                     'callback-frame', 'callback-prelude', 'direct-prelude',
                     'callback-prelude-repeat'):
            self.assertIn(mode, flow)
        self.assertIn('V997_MSVC_DOUBLE_TIME mode=$mode valid=1 repeat_refused=1 original_execution=0', flow)
        self.assertIn('V989_SHARED_DETAIL phase=1 depth=2', flow)
        self.assertIn("UNDERCOVER_V1015_ERROR_COMPLETION='1'", flow)
        self.assertIn("UNDERCOVER_V1021_ERROR_FRONTIER='1'", flow)
        self.assertIn("$direct.Replace('queue_match=1','queue_match=0').Replace('admitted=1','admitted=0')", flow)
        self.assertNotIn("$direct.Replace('queue_match=1 admitted=1'", flow)
        self.assertNotIn('WII_ORIGINAL_DOL_ID', flow)
        self.assertNotIn('upload-artifact', flow)


if __name__ == '__main__':
    unittest.main()
