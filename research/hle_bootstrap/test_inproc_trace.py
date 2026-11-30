import os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inproc_trace as t  # noqa: E402

LOG = (b"noise\n"
       b"NATIVE_TRACE_TOTALS entries=2 distinct=2 hle_distinct=0 leaves=2 nonnormal_leaves=1 resumes=9 "
       b"unknown_dispatch=0 coalesced=8 foreign=0 table_overflow=0 ring_wrapped=0\n"
       b"NATIVE_TRACE_STOP_DETAIL kind=deliberate_exit code=0 site=harness.cpp:43\n"
       b"NATIVE_TRACE_EVENT part=head seq=0 pc=0x8000403c lr=0x00000000\n"
       b"NATIVE_TRACE_STOP kind=deliberate_exit\n")


class P(unittest.TestCase):
    def test_public_line_has_no_addresses(self):
        totals, detail, ev = t.parse(LOG)
        line = t.public_line(totals, detail)
        self.assertIn("stop=deliberate_exit site=harness.cpp:43", line)
        self.assertIn("entries=2", line)
        self.assertNotIn("0x", line)
        self.assertIn("boot_verified=0", line)
        self.assertEqual(len(ev), 1)

    def test_non_deliberate_hides_site(self):
        log = LOG.replace(b"deliberate_exit code=0", b"crash code=11")
        totals, detail, _ = t.parse(log)
        self.assertNotIn("site=", t.public_line(totals, detail))

    def test_missing_rows_fail(self):
        with self.assertRaises(ValueError):
            t.parse(b"nothing\n")

    def test_oversize_fails(self):
        with self.assertRaises(ValueError):
            t.parse(b"x" * (t.MAX_LOG + 1))

    def test_private_report_refused_in_checkout(self):
        d = tempfile.mkdtemp()
        subprocess.run(["git", "init", "-q", d], check=True)
        log = os.path.join(d, "l.txt")
        open(log, "wb").write(LOG)
        rc = t.main(["--log", log, "--private-report", os.path.join(d, "r.txt")])
        self.assertEqual(rc, 2)
        self.assertFalse(os.path.exists(os.path.join(d, "r.txt")))

    def test_private_report_written_outside(self):
        d = tempfile.mkdtemp()
        log = os.path.join(d, "l.txt")
        open(log, "wb").write(LOG)
        rep = os.path.join(d, "r.txt")
        self.assertEqual(t.main(["--log", log, "--private-report", rep]), 0)
        self.assertIn("pc=0x8000403c", open(rep).read())


if __name__ == "__main__":
    unittest.main()
