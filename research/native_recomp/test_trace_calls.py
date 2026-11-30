import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import windows_full_build_v426 as win

sys.path.insert(0, str(Path(__file__).parent))
import trace_calls as t

CSV = 'Name,Location,Size\n__start,8000403C,32\nOSInit,80005000,64\nmain,80006000,128\n'
LINE1 = b'[CALL] 0x8000403C lr=0x8000401C r3=0x1234 r4=0x0 r5=0x0 r6=0x0 r7=0x0 r13=0x0 r1=0x80000000'
LINE2 = b'[CALL] 0x80005000 lr=0x80004060 r3=0xdeadbeef r4=0x1 r5=0x2 r6=0x3 r7=0x4 r13=0x5 r1=0x80000000'


class CallTrace(unittest.TestCase):
    def test_exact_head_tail_and_private_symbols(self):
        trace = t.analyze(LINE1 + b'\n' + LINE2 + b'\n' + LINE1 + b'\n', CSV, 0)
        self.assertEqual((trace.total, trace.mapped, trace.distinct), (3, 3, 2))
        self.assertEqual([e.name for e in trace.first], ['__start', 'OSInit', '__start'])
        self.assertEqual([e.name for e in trace.tail], ['__start', 'OSInit', '__start'])
        self.assertEqual([e.name for e in trace.first_seen], ['__start', 'OSInit'])
        self.assertEqual(trace.termination, 'zero_ambiguous')
        self.assertNotIn('8000', trace.public_line())
        self.assertNotIn('__start', trace.public_line())
        self.assertIn('0x8000403C', trace.private_report())

    def test_bounded_head_tail(self):
        rows = (LINE1 + b'\n') * 90 + (LINE2 + b'\n') * 12
        trace = t.analyze(rows, CSV, 0)
        self.assertEqual(trace.total, 102)
        self.assertEqual(len(trace.first), t.HEAD)
        self.assertEqual(len(trace.tail), t.TAIL)
        self.assertEqual(trace.tail[-1].name, 'OSInit')

    def test_counts_only_traced_entries_after_alarm(self):
        raw = LINE1 + b'\n' + t.ALARM + b'original_return=1\n' + LINE2 + b'\n'
        trace = t.analyze(raw, CSV, 0)
        self.assertEqual(trace.after_alarm_entries, 1)
        self.assertIn('after_alarm_entries=1', trace.public_line())
        self.assertEqual(t.analyze(LINE1, CSV, 0).after_alarm_entries, 0)

    def test_unmapped_and_ambiguous_are_not_mapped(self):
        csv = CSV + 'alias,80005000,64\n'
        trace = t.analyze(LINE2 + b'\n', csv, 0)
        self.assertEqual(trace.tail[0].name, 'ambiguous')
        self.assertEqual(trace.mapped, 0)
        self.assertEqual(t.analyze(b'[CALL] 0x80007000 lr=0x80006000 r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 r13=0x0 r1=0x0' + b'\n', CSV, 0).mapped, 0)

    def test_invalid_symbols_rejected(self):
        for csv in ('', 'bad\n', 'Name,Location,Size\ninvalid,FFFF,100\n',
                    'Name,Location,Size\nmain,80006000,-1\n',
                    'Name,Location,Size\nmain,80006000,1,extra\n'):
            with self.subTest(csv=csv), self.assertRaises(ValueError):
                t.analyze(LINE1, csv, 0)

    def test_stop_cannot_be_forged_by_substring(self):
        s = t.analyze(b'prefix NATIVE_TRACE_STOP kind=deliberate_exit\n', CSV, 0)
        self.assertEqual(s.termination, 'zero_ambiguous')
        s = t.analyze(t.STOP + b'\n', CSV, 0)
        self.assertEqual(s.termination, 'deliberate_exit')
        self.assertEqual(t.analyze(t.STOP, CSV, 124).termination, 'nonzero_exit')
        self.assertEqual(t.analyze(t.STOP, CSV, -11).termination, 'exception')
        self.assertEqual(t.analyze(t.STOP, CSV, 0, True).termination, 'timeout')

    def test_no_evidence_of_main_without_traced_entry(self):
        self.assertFalse(t.analyze(LINE1, CSV, 0).main_observed)
        self.assertTrue(t.analyze(b'[CALL] 0x80006000 lr=0x80004060 r3=0x0 r4=0x0 r5=0x0 r6=0x0 r7=0x0 r13=0x0 r1=0x0' + b'\n', CSV, 0).main_observed)

    def test_rejects_unbounded_or_wrong_input(self):
        with self.assertRaises(ValueError):
            t.analyze(b'a' * (t.MAX_LOG + 1), CSV, 0)
        with self.assertRaises(ValueError):
            t.analyze('not bytes', CSV, 0)

    def test_private_report_refuses_git_checkout(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            (base / '.git').mkdir()
            with self.assertRaisesRegex(ValueError, 'checkout'):
                t.private_output(base / 'trace.log', 'guest symbols')
            self.assertFalse((base / 'trace.log').exists())

    def test_cli_writes_private_report_and_public_summary(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            (base / 'log').write_bytes(LINE1 + b'\n')
            (base / 'symbols').write_text(CSV)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = t.main(['--log', str(base / 'log'), '--symbols', str(base / 'symbols'),
                             '--exit-code', '0', '--private-report', str(base / 'private')])
            self.assertEqual(rc, 0)
            self.assertTrue((base / 'private').exists())
            self.assertIn('__start', (base / 'private').read_text())
            self.assertNotIn('__start', out.getvalue())
            self.assertNotIn('8000403C', out.getvalue())
            self.assertEqual(t.main(['--log', str(base / 'log'), '--symbols', str(base / 'symbols'),
                                     '--exit-code', '0', '--private-report', str(base / 'private')]), 1)


    def test_exact_runtime_trace_is_invisible_to_execution_audit(self):
        # The private trace still sees both calls. The strict callback
        # auditor sees only the original guest execution witnesses.
        alarm = t.ALARM + b'original_return=1'
        callback = b'V1095_AFTER_ALARM_PREFIX original_indirect=1'
        raw = LINE1 + b'\r\n' + alarm + b'\n' + LINE2 + b'\n' + callback + b'\n'
        self.assertEqual(t.audit_view(raw), alarm + b'\n' + callback + b'\n')
        native = t.analyze(raw, CSV, 0)
        self.assertEqual(native.total, 2)
        self.assertEqual(native.after_alarm_entries, 1)
        self.assertEqual(native.tail[-1].name, 'OSInit')

    def test_malformed_trace_lines_cannot_hide_audit_failure(self):
        # Only the exact pinned runtime format may be omitted. An unknown
        # debug line must remain present, not silently authenticate a prefix.
        alarm = t.ALARM + b'original_return=1'
        invalid = (
            LINE1 + b' injected=1',
            b'[CALL] 0x8000403C lr=0x8000401C',
            LINE1.replace(b'r13=0x0', b'r13=0xG'),
            LINE1.replace(b'0x8000403C', b'0x1000403C', 1),
            LINE1.replace(b'0x8000403C', b'0x8000403D', 1),
            b'prefix ' + LINE1,
            b'[NullCall] no-op',
            b'V1095_AFTER_ALARM_FAULT route=1 prefix=0 stage=0',
        )
        for row in invalid:
            with self.subTest(row=row):
                raw = alarm + b'\n' + row + b'\n'
                self.assertEqual(t.audit_view(raw), raw)
                if row.startswith(b'[CALL]'):
                    self.assertEqual(t.analyze(row, CSV, 0).total, 0)
        with self.assertRaises(ValueError):
            t.audit_view(b'0' * (t.MAX_LOG + 1))
        with self.assertRaises(ValueError):
            t.audit_view('not bytes')

    def test_trace_view_retains_original_rows_and_log_bytes(self):
        raw = b'V995_RESULT ok=1\r\n' + LINE2 + b'\r\n' + b'V1402_RESULT ok=1\r\n'
        self.assertEqual(t.audit_view(raw), b'V995_RESULT ok=1\r\nV1402_RESULT ok=1\r\n')
        self.assertIn(LINE2, raw)



    def test_post_terminal_call_cannot_be_hidden(self):
        # A trace before/inside the authentic V1402 witness sequence is
        # informational; a trace after the terminal success is evidence of
        # further guest function entry and must invalidate the strict audit.
        from test_windows_success_callback_v1402 import SUCCESS
        from windows_success_callback_v1402 import inspect
        before = LINE1 + b'\n' + SUCCESS
        self.assertEqual(t.audit_view(before), SUCCESS)
        self.assertTrue(inspect(t.audit_view(before), 0)[1])
        after = LINE1 + b'\n' + SUCCESS + LINE2 + b'\n'
        self.assertEqual(t.audit_view(after), SUCCESS + LINE2 + b'\n')
        self.assertFalse(inspect(t.audit_view(after), 0)[1])
        self.assertEqual(t.audit_view(LINE1 + b'\n' + LINE2 + b'\n'),
                         LINE1 + b'\n' + LINE2 + b'\n')



class OptionalIntegration(unittest.TestCase):
    def test_build_uses_module_re_not_unbound_local(self):
        # Original V1402 owner run 46324585606 linked and launched the image,
        # then crashed while checking its trace because this function had an
        # unrelated later 'import re' in a diagnostic branch.
        # This source-only invariant prevents repeat loss of a private run.
        self.assertNotIn('re', win.build.__code__.co_varnames)
        self.assertIsNotNone(win.re.fullmatch(r'V[0-9]+', 'V1402'))


    def test_native_trace_disabled_unless_explicit_opt_in(self):
        for value, expected in ((None, False), ('', False), ('0', False),
                                ('true', False), ('1', True)):
            with self.subTest(value=value):
                with mock.patch.dict(win.os.environ, {}, clear=False):
                    win.os.environ.pop('UNDERCOVER_NATIVE_TRACE_SUMMARY', None)
                    if value is not None:
                        win.os.environ['UNDERCOVER_NATIVE_TRACE_SUMMARY'] = value
                    self.assertIs(win.native_call_trace_enabled(), expected)


    def test_optional_trace_valid_summary_is_reported(self):
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            summary = ('NATIVE_CALL_TRACE status=ok entries=2 distinct_sample=2 '
                       'unique_capped=0 mapped_entries=2 main_name_seen=0 '
                       'after_alarm_entries=1 stop=zero_ambiguous boot_verified=0')
            def fake_command(args, log, seconds, timeout_status=None):
                self.assertEqual(seconds, 30)
                self.assertIn('--private-report', args)
                self.assertNotIn('--timed-out', args)
                timeout_status['expired'] = False
                log.write_text(summary, encoding='utf-8')
                return 0
            with mock.patch.object(win, 'command', side_effect=fake_command):
                self.assertEqual(win.optional_call_trace(work,work,work/'symbols.csv',0,False),
                                 summary)

    def test_optional_trace_failure_does_not_mask_original_audit(self):
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            unavailable='NATIVE_CALL_TRACE status=unavailable boot_verified=0'
            for exit_status, contents, expired in (
                (1, '', False),
                (0, 'leaking pc=0x8000403C', False),
                (124, '', True),
            ):
                with self.subTest(exit_status=exit_status, contents=contents):
                    def fake_command(args, log, seconds, timeout_status=None):
                        self.assertIn('--timed-out', args)
                        timeout_status['expired'] = expired
                        log.write_text(contents, encoding='utf-8')
                        return exit_status
                    with mock.patch.object(win, 'command', side_effect=fake_command):
                        self.assertEqual(win.optional_call_trace(
                            work,work,work/'symbols.csv',124,True), unavailable)
            with mock.patch.object(win, 'command', side_effect=OSError('private error')):
                self.assertEqual(win.optional_call_trace(work,work,work/'symbols.csv',0,False),
                                 unavailable)


if __name__ == '__main__':
    unittest.main()
