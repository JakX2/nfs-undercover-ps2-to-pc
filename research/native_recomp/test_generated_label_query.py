import re
import unittest
from generated_label_query import GeneratedLabelQuery


class GeneratedLabelQueryTests(unittest.TestCase):
    def test_canonical_matches_legacy_per_root_scans(self):
        roots = (0, 4, 0xabcdef00, 0xabcdef04, 0xffffffff)
        q = GeneratedLabelQuery(roots)
        lines = ('loc_0: ;', 'LOC_4: ;', 'loc_ABCDEF00: ;',
                 'loc_abcdef04: ;', 'loc_0abcdef04: ;',
                 ' loc_FFFFFFFF: ;', 'loc_FFFFFFFF: ;\r',
                 'loc_FFFFFFFF: ; extra', 'loc_FFFFFFFF: ;',
                 'loc_ABCDEF00: ;', '')
        for source in ('', *lines, '\n'.join(lines), '\n'.join(reversed(lines))):
            with self.subTest(source=source):
                expected = {pc for pc in roots if re.search(
                    r'(?mi)^loc_' + f'{pc:X}' + r': ;$', source)}
                self.assertEqual(q.present(source), expected)

    def test_numeric_prefilter_includes_legacy_body_spellings(self):
        q = GeneratedLabelQuery((0, 4, 0xabcdef00))
        for spelling in ('0', '000', '4', '0004', 'ABCDEF00', '00abcdef00'):
            for prefix in ('', '\n', 'void fn_1(CPUContext& ctx) {'):
                self.assertTrue(q.may_contain_numeric(prefix + 'LOC_' + spelling + ': ;'))
        for source in ('', 'loc_5: ;', 'loc_abcdef01: ;', 'loc_abcdef000: ;'):
            self.assertFalse(q.may_contain_numeric(source))

    def test_queries_do_not_cache_previous_shard_content(self):
        q = GeneratedLabelQuery((4,))
        self.assertEqual(q.present('loc_4: ;'), {4})
        self.assertEqual(q.present('loc_8: ;'), set())
        self.assertFalse(q.may_contain_numeric('loc_8: ;'))

    def test_bounded_addresses(self):
        for roots in ((), (1, 1), (-1,), (2**32,), (True,), ('4',), ([],), range(65)):
            with self.subTest(roots=roots), self.assertRaises(ValueError):
                GeneratedLabelQuery(roots)


if __name__ == '__main__':
    unittest.main()
