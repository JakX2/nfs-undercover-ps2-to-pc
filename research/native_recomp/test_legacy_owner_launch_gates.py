"""Static contract for explicitly requested historical owner regressions.

This tests workflow source, not a GitHub Actions expression evaluator or
original game execution. Current V1421+ owner workflows are not modified.
"""
from pathlib import Path
import re
import unittest

WORKFLOWS = Path(__file__).resolve().parents[2] / '.github/workflows'
PRIVATE = ("github.ref == 'refs/heads/research/wii-native-recomp-preflight'"
           " && vars.WII_GHIDRA_PRIVATE_ENABLED == 'true'")
MANUAL = "github.event_name == 'workflow_dispatch' && " + PRIVATE
FAST = ("github.event_name == 'push' && " + PRIVATE +
        " && contains(github.event.head_commit.message, '[legacy-fast-owner-run]')")


def job(text, name):
    marker = f'  {name}:\n'
    if text.count(marker) != 1:
        raise AssertionError('missing or duplicated job')
    body = text.split(marker, 1)[1]
    return re.split(r'(?m)^  [a-zA-Z0-9_-]+:\s*$', body, maxsplit=1)[0]


def condition(body):
    matches = re.findall(r'(?m)^    if: (.+)$', body)
    if len(matches) != 1:
        raise AssertionError('missing or duplicated owner gate')
    return matches[0]


class HistoricalOwnerGateTests(unittest.TestCase):
    def test_scoped_legacy_jobs_manual_only(self):
        for file, owner in (
            ('wii-v594-report-translation.yml', 'owner-translation'),
            ('wii-v603-full-report.yml', 'owner-report-execution'),
            ('wii-v609-full-arena.yml', 'owner-arena-preflight'),
            ('wii-v616-full-irq.yml', 'owner-irq-preflight'),
        ):
            with self.subTest(file=file):
                source = (WORKFLOWS/file).read_text(encoding='utf-8')
                self.assertIn('  workflow_dispatch:', source)
                self.assertIn('  push:', source)
                self.assertIn('cancel-in-progress: false', source)
                original_free = job(source, 'original-free')
                self.assertNotRegex(original_free, r'(?m)^    if:')
                body = job(source, owner)
                self.assertEqual(condition(body), MANUAL)
                self.assertIn('needs: original-free', body)
                self.assertIn('WII_ORIGINAL_DOL_ID', body)
                self.assertIn('if: always()', body)

    def test_broad_fast_suite_requires_explicit_push_marker(self):
        source = (WORKFLOWS/'wii-continuous-startup.yml').read_text(encoding='utf-8')
        self.assertIn("'research/native_recomp/**'", source)
        self.assertIn('  workflow_dispatch:', source)
        self.assertIn('  push:', source)
        self.assertIn('cancel-in-progress: false', source)
        self.assertNotRegex(job(source, 'synthetic-startup'), r'(?m)^    if:')
        self.assertEqual(condition(job(source, 'owner-startup')), MANUAL)
        fast = job(source, 'fast-owner-startup')
        self.assertEqual(condition(fast), FAST)
        self.assertIn('needs: synthetic-startup', fast)
        self.assertIn('WII_ORIGINAL_DOL_ID', fast)
        self.assertIn('if: always()', fast)

    def test_current_owner_authorization_unchanged(self):
        source = (WORKFLOWS/'wii-v1421-windows-wireless-owner.yml').read_text(encoding='utf-8')
        body = job(source, 'owner-original-windows')
        self.assertIn("contains(github.event.head_commit.message, '[v1421-owner-run]')",
                      condition(body))
        self.assertIn('needs: source-gates', body)
        self.assertNotIn('[legacy-fast-owner-run]', body)


if __name__ == '__main__':
    unittest.main()
