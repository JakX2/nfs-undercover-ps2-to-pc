#!/usr/bin/env python3
"""Synthetic V982 guarded time/frontier MSVC source staging and path security."""
import tempfile
import unittest
from pathlib import Path
from prepare_windows_composed_frontier_v982 import (
    HERE,FRONTIER,GEOMETRY,stage,
)
from prepare_windows_composed_time_v976 import SWITCH

class WindowsSyntheticSecondFrontier(unittest.TestCase):
    def test_exact_v958_time_plus_frontier_header(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'fresh'
            count=stage(dest)
            self.assertGreaterEqual(count,30)
            p=dest/'v958_private_second_ack.h'
            h=p.read_text(encoding='utf-8')
            self.assertEqual(h.count(SWITCH),1)
            self.assertEqual(h.count(FRONTIER),1)
            self.assertLess(h.index(SWITCH),h.index(FRONTIER))
            for marker in ('time_call=','time_spans','time_edges','msr_sites',
                           'transfer_call=','transfer_branch=',
                           'transfer_callback=','transfer_data=','transfer_slots='):
                self.assertIn(marker,h)
            self.assertTrue(h.endswith(GEOMETRY))
            self.assertEqual(
                (dest/'wii_si_transfer_arguments_v981.h').read_bytes(),
                (HERE/'wii_si_transfer_arguments_v981.h').read_bytes())
            self.assertNotIn('NfsMWRelease',h)
            self.assertNotIn('V981_TRANSFER_FRONTIER type=',h)
            probe=(dest/'probe.cpp').read_text(encoding='utf-8')
            self.assertEqual(probe.count('uint8_t read8(uint32_t a)'),1)
            self.assertIn('3u-(a&3u)',probe)
            self.assertEqual(probe.count('uint32_t read32(uint32_t a)'),1)
            self.assertEqual(probe.count('V982_TRANSFER_ARGS valid=1'),1)
            self.assertIn('inspect_si_transfer_arguments(q,Data,Slots,Callback)',probe)
            self.assertIn('mismatch.mismatch_mask==4u',probe)
            self.assertIn('q.mmu.read8(Ptr)==1u',probe)
            self.assertIn('!no_callback.callback_known',probe)
            self.assertIn('bad_channel.channel==4u',probe)
            self.assertEqual(probe.count('V982_FRONTIER_REFUSAL missing_time='),1)
            self.assertIn('need(!v958::start(c,frame));',probe)
            self.assertIn('!v958::active()&&!v958::frame',probe)
            self.assertIn('v958::time_enabled()',probe)
            self.assertIn('v958::post_enabled()',probe)
            with self.assertRaises(ValueError):
                stage(dest)

    def test_untrusted_or_nested_destinations_refused(self):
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
