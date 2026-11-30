import os, sys, tempfile, unittest
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_call_trace as a  # noqa: E402


class Rewrite(unittest.TestCase):
    def test_rewrites_and_includes_once(self):
        new, n = a.rewrite_text('#include <a>\nvoid f(){ std::_Exit(3); std::_Exit(0); }\n')
        self.assertEqual(n, 2)
        self.assertIn("NWII_TRACE_EXIT(3)", new)
        self.assertEqual(new.count(a._INCLUDE), 1)
        again, n2 = a.rewrite_text(new)
        self.assertEqual((again, n2), (new, 0))

    def test_directory_pass(self):
        d = Path(tempfile.mkdtemp())
        (d / "x.h").write_text("#include <a>\nint f(){std::_Exit(1);}\n")
        (d / "y.txt").write_text("std::_Exit(1)")
        self.assertEqual(a.rewrite_exits(d), (1, 1, 0))
        self.assertIn("std::_Exit(1)", (d / "y.txt").read_text())


class Patch(unittest.TestCase):
    def synthetic(self):
        return "".join(old for old, _, n in a.EDITS for _ in range(n))

    def test_apply_idempotent(self):
        s = self.synthetic()
        p = a.patch_source(s)
        self.assertNotEqual(p, s)
        self.assertEqual(a.patch_source(p), p)

    def test_missing_anchor_fails_closed(self):
        s = self.synthetic().replace(a.EDITS[0][0], "", 1)
        with self.assertRaises(a.SeamError):
            a.patch_source(s)

    def test_duplicated_anchor_fails_closed(self):
        with self.assertRaises(a.SeamError):
            a.patch_source(self.synthetic() + a.EDITS[1][0])

    @unittest.skipUnless(os.environ.get("NWII_UPSTREAM_ROOT"), "needs pinned upstream tree")
    def test_real_upstream(self):
        r = Path(os.environ["NWII_UPSTREAM_ROOT"]) / a.RECOMPILER
        a.patch_source(r.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
