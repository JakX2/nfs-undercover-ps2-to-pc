#!/usr/bin/env python3
"""Original-free replay regression for V71 tail roots and V76 backward tails."""
import tempfile
import unittest
from pathlib import Path
import apply_explicit_tail_roots_v71 as v71
import apply_explicit_backward_tails_v76 as v76


class PatchReentryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / v71.FILE
        self.path.parent.mkdir(parents=True)
        self.baseline = (
            '// synthetic analyzer, not game code\n'
            + v71.OLD_ROOTS + '  // follow-up\n'
            + v71.OLD_BRANCH + '\n            /* body */\n'
            + 'func.hle_hook_name = scanner.match(opcodes);\n'
        )
        self.path.write_text(self.baseline, encoding='utf-8')

    def test_exact_v76_overlay_uses_shared_source_without_reverting(self):
        self.assertTrue(v71.apply(self.root, strict_native=True))
        self.assertTrue(v76.apply(self.root))
        expected = self.path.read_text()
        self.assertEqual(expected.count(v71.V76_BRANCH), 1)
        self.assertFalse(v71.apply(self.root, strict_native=True))
        self.assertFalse(v76.apply(self.root))
        self.assertEqual(self.path.read_text(), expected)
        self.assertNotIn('scanner.match(opcodes)', expected)

    def test_v71_can_be_replayed_before_strict_native_switch(self):
        self.assertTrue(v71.apply(self.root))
        self.assertTrue(v76.apply(self.root))
        self.assertFalse(v71.apply(self.root))
        self.assertTrue(v71.apply(self.root, strict_native=True))
        self.assertFalse(v71.apply(self.root, strict_native=True))
        self.assertEqual(self.path.read_text().count(v71.V76_BRANCH), 1)

    def test_original_and_v71_states_remain_supported(self):
        self.assertTrue(v71.apply(self.root, strict_native=True))
        self.assertFalse(v71.apply(self.root, strict_native=True))
        self.assertEqual(self.path.read_text().count(v71.NEW_BRANCH), 1)

    def test_v76_requires_v71_first(self):
        with self.assertRaises(ValueError):
            v76.apply(self.root)
        self.assertEqual(self.path.read_text(), self.baseline)

    def test_malformed_overlay_not_accepted(self):
        self.assertTrue(v71.apply(self.root, strict_native=True))
        self.assertTrue(v76.apply(self.root))
        original = self.path.read_text()
        damaged = original.replace('target < func_start', 'target <= func_start')
        self.path.write_text(damaged)
        with self.assertRaises(ValueError):
            v71.apply(self.root, strict_native=True)
        self.assertEqual(self.path.read_text(), damaged)

    def test_partial_root_upgrade_fails_closed(self):
        damaged = self.baseline.replace(v71.OLD_ROOTS, v71.NEW_ROOTS)
        self.path.write_text(damaged)
        with self.assertRaises(ValueError):
            v71.apply(self.root)
        self.assertEqual(self.path.read_text(), damaged)

    def test_duplicate_backward_predicate_fails_closed(self):
        self.assertTrue(v71.apply(self.root, strict_native=True))
        self.assertTrue(v76.apply(self.root))
        original = self.path.read_text()
        damaged = original + '\n' + v71.V76_BRANCH
        self.path.write_text(damaged)
        with self.assertRaises(ValueError):
            v71.apply(self.root, strict_native=True)
        self.assertEqual(self.path.read_text(), damaged)


if __name__ == '__main__':
    unittest.main()
