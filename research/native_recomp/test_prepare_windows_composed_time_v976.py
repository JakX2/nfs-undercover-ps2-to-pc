#!/usr/bin/env python3
"""Original-free V976 macro/geometry staging and path security tests."""
import tempfile
import unittest
from pathlib import Path
from prepare_windows_composed_time_v976 import HERE,SWITCH,TIME_GEOMETRY,stage
from prepare_windows_composed_ack_v971 import CMAKE

class WindowsSyntheticTime(unittest.TestCase):
    def test_exact_v958_mmio_with_v975_feature_macro(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'fresh'
            count=stage(dest)
            self.assertGreaterEqual(count,30)
            h=(dest/'v958_private_second_ack.h').read_text(encoding='utf-8')
            self.assertEqual(h.count(SWITCH),1)
            for marker in ('inline constexpr std::array<AckCallSpan,7> time_spans',
                           'inline constexpr std::array<AckCallEdge,7> time_edges',
                           'inline constexpr std::array<AckMsrSite,2> msr_sites',
                           'inline constexpr uint32_t time_call='):
                self.assertEqual(h.count(marker),1)
            self.assertTrue(h.endswith(TIME_GEOMETRY))
            self.assertEqual((dest/'CMakeLists.txt').read_text(encoding='utf-8'),CMAKE)
            si=(dest/'wii_si_binding_v512.h').read_text(encoding='utf-8')
            self.assertIn('v958::ack.read(active_->controller_,off,value)',si)
            self.assertIn('v958::ack.write(active_->controller_,*off,value)',si)
            self.assertNotIn('NfsMWRelease',h)
            self.assertNotIn('UNDERCOVER_V981_PRIVATE_FRONTIER',h)
            with self.assertRaises(ValueError):
                stage(dest)

    def test_refuse_nonexistent_host_or_directory_alias(self):
        with tempfile.TemporaryDirectory() as td:
            parent=Path(td)
            with self.assertRaises(ValueError):
                stage(parent/'new',parent/'missing')
            with self.assertRaises(ValueError):
                stage(parent/'nested',parent)
            with self.assertRaises(ValueError):
                stage(HERE/'new',HERE)

if __name__=='__main__':
    unittest.main()
