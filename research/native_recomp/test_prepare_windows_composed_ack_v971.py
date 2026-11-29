#!/usr/bin/env python3
"""Verify MSVC-composed synthetic second ACK owner isolation and MMIO staging."""
import tempfile
import unittest
from pathlib import Path
from prepare_windows_composed_ack_v971 import stage,SEAM

class ComposedAckSource(unittest.TestCase):
    def test_composed_original_free_headers_are_exactly_owned(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'stage'
            count=stage(out)
            self.assertGreaterEqual(count,30)
            si=(out/'wii_si_binding_v512.h').read_text()
            self.assertIn('handoff_second_ack(v958::ack',si)
            self.assertIn('v958::ack.read',si)
            self.assertIn('v958::ack.write',si)
            self.assertIn('v958::ack.stage()',si)
            device=(out/'wii_postack_transfer_device_v771.h').read_text()
            self.assertEqual(device.count('inline thread_local PostAckTransferDevice si_transfer_device{};'),1)
            self.assertNotIn(SEAM,device)
            self.assertEqual((out/'probe.cpp').read_bytes(),
                             (Path(__file__).parent/'test_second_ack_mmio_v964.cpp').read_bytes())
            self.assertEqual((out/'successor.cpp').read_bytes(),
                             (Path(__file__).parent/'test_post_second_ack_v961.cpp').read_bytes())
            self.assertEqual((out/'v958_private_second_ack.h').read_bytes(),
                             (Path(__file__).parent/'synthetic_second_ack_expectations_v959.h').read_bytes())
            with self.assertRaises(ValueError):
                stage(out)

    def test_source_only_rejects_bad_paths(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            with self.assertRaises(ValueError):stage(root)
            missing=root/'not-present'
            with self.assertRaises(ValueError):stage(root/'out',missing)
            try:
                (root/'link').symlink_to(missing)
            except (OSError,NotImplementedError):
                pass
            else:
                with self.assertRaises(ValueError):stage(root/'link')

if __name__=='__main__':
    unittest.main()
