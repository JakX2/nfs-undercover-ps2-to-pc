"""Synthetic tests; no proprietary input or compiler required."""
import unittest
from run_wiikit_build import parse_report, validate_linkcheck

REPORT = """units            2 (0 gaps)
entries          3 (1 inside units)
instructions     12
switch tables    1 resolved, 2 unresolved
bad targets      1
hooks            2 functions, 1 data symbols
unsupported      {'synthetic': 4}
files            1
time             0.1 s
bad target 80000000 -> 80000010
"""
TABLE = """extern const PPCFuncEntry g_ppc_funcs[] = {
    {0x80000000u, fn_80000000},
    {0x80000004u, fn_80000004},
    {0x80000008u, fn_80000008},
};
extern const size_t g_ppc_nfuncs = 3;
"""

class WiiKitReportTests(unittest.TestCase):
    def test_partial_translation_is_distinguished(self):
        d = parse_report(REPORT, TABLE, {0x80000000, 0x80000008, 0x8000000C})
        self.assertEqual(d["mapped"], 2)
        self.assertEqual(d["missing"], 1)
        self.assertEqual(d["unsupported"], 4)
        self.assertEqual(d["switch_unresolved"], 2)
        self.assertEqual(d["bad_targets"], 1)

    def test_clean_report(self):
        r = REPORT.replace("{'synthetic': 4}", "none").replace("2 unresolved", "0 unresolved")
        d = parse_report(r, TABLE, {0x80000000, 0x80000008})
        self.assertEqual(d["missing"], 0)
        self.assertEqual(d["unsupported"], 0)

    def test_duplicate_dispatch_and_wrong_count_refused(self):
        with self.assertRaises(ValueError):
            parse_report(REPORT, TABLE.replace("0x80000008u", "0x80000004u"), set())
        with self.assertRaises(ValueError):
            parse_report(REPORT, TABLE.replace("g_ppc_nfuncs = 3", "g_ppc_nfuncs = 4"), set())

    def test_invalid_unsupported_count_refused(self):
        with self.assertRaises(ValueError):
            parse_report(REPORT.replace("{'synthetic': 4}", "{'synthetic': -1}"), TABLE, set())

    def test_linkcheck_requires_correct_count(self):
        s = "linked 3 recompiled functions; first 80000000, last 80000008"
        validate_linkcheck(s, 3)
        with self.assertRaises(ValueError):
            validate_linkcheck(s, 4)

if __name__ == "__main__":
    unittest.main()
