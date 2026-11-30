import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from audit_upstream_trace_transport import EXPECTED, PIN, inspect, verify_refs


def sample():
    return b'\n'.join(
        f'HEAD:{path}:{i}:    {line}'.encode('utf-8')
        for i, (path, line) in enumerate(EXPECTED.elements(), 1)
    ) + b'\n'


class UpstreamTraceTests(unittest.TestCase):
    def test_exact_inventory_order_and_format(self):
        raw = sample()
        self.assertEqual(verify_refs(raw), 7)
        self.assertEqual(verify_refs(b'\r\n'.join(reversed(raw.splitlines()))), 7)

    def test_new_consumer_missing_or_changed_line_refused(self):
        raw = sample()
        extra = b'HEAD:nWiiRuntime/src/core/extra.cpp:99:if(g_trace_calls) run();\n'
        for bad in (raw+extra, raw.split(b'\n', 1)[1],
                    raw.replace(b'extern bool', b'extern int'),
                    raw+raw, raw.replace(b'HEAD:', b'OTHER:', 1),
                    raw.replace(b':1:', b':0:', 1),
                    b'', b'\xff', b'x'*65537):
            with self.subTest(case=bad[:40]), self.assertRaises(ValueError):
                verify_refs(bad)

    def test_pin_and_committed_tree_are_required(self):
        with patch('audit_upstream_trace_transport.subprocess.check_output',
                   side_effect=[PIN.encode()+b'\n', sample()]) as run:
            self.assertEqual(inspect(Path('upstream')), 7)
            args = run.call_args.args[0]
            self.assertEqual(args[-4:], ['HEAD', '--', 'nWiiRuntime', 'nWiiRecomp'])
        with patch('audit_upstream_trace_transport.subprocess.check_output',
                   return_value=b'wrong\n') as run:
            with self.assertRaises(ValueError):
                inspect(Path('upstream'))
            self.assertEqual(run.call_count, 1)
        with patch('audit_upstream_trace_transport.subprocess.check_output',
                   side_effect=subprocess.CalledProcessError(1, ['git'])):
            with self.assertRaises(subprocess.CalledProcessError):
                inspect(Path('upstream'))


if __name__ == '__main__':
    unittest.main()
