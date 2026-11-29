#!/usr/bin/env python3
"""V984 existing synthetic complete time/frontier staged for native MSVC."""
import tempfile
import unittest
from pathlib import Path
from prepare_windows_v984_msvc_composed import (
    HERE,PROBE,EXPECT,PREDECESSOR,stage,
)
from prepare_windows_composed_ack_v971 import CMAKE

class WindowsSyntheticFullFrontier(unittest.TestCase):
    def test_exact_gcc_proven_public_fixture_and_exclusive_si_binding(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'fresh'
            count=stage(dest)
            self.assertGreaterEqual(count,30)
            self.assertEqual((dest/'v958_private_second_ack.h').read_bytes(),
                             (HERE/EXPECT).read_bytes())
            self.assertEqual((dest/'probe.cpp').read_bytes(),
                             (HERE/PROBE).read_bytes())
            self.assertEqual((dest/'CMakeLists.txt').read_text(encoding='utf-8'),CMAKE)
            si=(dest/'wii_si_binding_v512.h').read_text(encoding='utf-8')
            self.assertEqual(si.count('v958::ack.read(active_->controller_,off,value)'),1)
            self.assertEqual(si.count('v958::ack.write(active_->controller_,*off,value)'),1)
            self.assertEqual(si.count('handoff_second_ack(v958::ack'),1)
            self.assertIn('inline thread_local PostAckTransferDevice si_transfer_device{};',
                          (dest/'wii_postack_transfer_device_v771.h').read_text())
            self.assertNotIn('NfsMWRelease',(dest/'probe.cpp').read_text())
            with self.assertRaises(ValueError):
                stage(dest)

    def test_no_missing_host_nested_directory_or_modified_synthetic_sources(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            with self.assertRaises(ValueError):
                stage(root/'new',root/'missing')
            with self.assertRaises(ValueError):
                stage(root/'nested',root)
            with self.assertRaises(ValueError):
                stage(HERE/'new',HERE)
            # Known fixtures are genuine public source, not local owner
            # binary data. A foreign host without them must fail closed.
            foreign=root/'foreign'
            foreign.mkdir()
            for name in (PROBE,EXPECT,PREDECESSOR):
                with self.subTest(missing=name),self.assertRaises(ValueError):
                    stage(root/('bad-'+name),foreign)

if __name__=='__main__':
    unittest.main()
