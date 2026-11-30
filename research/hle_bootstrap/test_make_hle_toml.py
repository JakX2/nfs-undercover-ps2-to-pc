import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_hle_toml as m  # noqa: E402

CSV = "name,addr,size\nIOS_Open,80000100,288\nIOS_Close,80000200,168\n__OSInitSTM,80000300,280\nstatic_fn,80000400,4\nstatic_fn,80000500,4\n"


def write(d, name, text):
    p = os.path.join(d, name)
    with open(p, "w") as f:
        f.write(text)
    return p


class Sanitize(unittest.TestCase):
    def test_matches_upstream_loader(self):
        self.assertEqual(m.sanitize("a-b.c"), "a_b_c")
        self.assertEqual(m.sanitize("9lives"), "_9lives")
        self.assertEqual(m.sanitize("new"), "new_sym")


class Build(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.csv = write(self.d, "s.csv", CSV)
        self.sym = m.load_symbols(self.csv)

    def test_binds_by_name(self):
        hooks, errs = m.build(self.sym, [("IOS_Open", "H_Open")], {"H_Open"})
        self.assertEqual(errs, [])
        self.assertEqual(hooks, {0x80000100: "H_Open"})

    def test_missing_symbol_is_error(self):
        _, errs = m.build(self.sym, [("NoSuchFn", "H")], None)
        self.assertEqual(errs, ["missing symbol: NoSuchFn"])

    def test_ambiguous_symbol_is_error(self):
        _, errs = m.build(self.sym, [("static_fn", "H")], None)
        self.assertTrue(errs[0].startswith("ambiguous symbol"))

    def test_unimplemented_handler_is_error(self):
        _, errs = m.build(self.sym, [("IOS_Open", "H_Open")], set())
        self.assertTrue(errs[0].startswith("handler not implemented"))

    def test_no_implemented_list_skips_that_check(self):
        hooks, errs = m.build(self.sym, [("IOS_Open", "H_Open")], None)
        self.assertEqual(errs, [])
        self.assertEqual(len(hooks), 1)

    def test_batch_parser_rejects_bad_lines(self):
        for bad in ("OnlyOneName\n", "a b c\n", "1bad H\n", "A H\nA H2\n"):
            p = write(self.d, "b.txt", bad)
            with self.assertRaises(ValueError):
                m.load_batch(p)

    def test_batch_parser_comments(self):
        p = write(self.d, "b.txt", "# c\n\nIOS_Open H_Open  # trailing\n")
        self.assertEqual(m.load_batch(p), [("IOS_Open", "H_Open")])


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()  # not a git checkout
        self.csv = write(self.d, "s.csv", CSV)
        self.batch = write(self.d, "b.txt", "IOS_Open H_Open\n__OSInitSTM H_Stm\n")
        self.impl = write(self.d, "i.txt", "H_Open\nH_Stm\n")

    def run_cli(self, *extra):
        out = os.path.join(self.d, "o.toml")
        rc = m.main(["--symbols", self.csv, "--batch", self.batch, "--out", out, *extra])
        return rc, out

    def test_writes_toml(self):
        rc, out = self.run_cli("--implemented", self.impl)
        self.assertEqual(rc, 0)
        with open(out) as f:
            text = f.read()
        self.assertIn("[hle_hooks]", text)
        self.assertIn('"80000100" = "H_Open"', text)
        self.assertIn('"80000300" = "H_Stm"', text)

    def test_fail_closed_writes_nothing(self):
        bad = write(self.d, "i2.txt", "H_Open\n")  # H_Stm missing
        rc, out = self.run_cli("--implemented", bad)
        self.assertEqual(rc, 1)
        self.assertFalse(os.path.exists(out))

    def test_report_has_names_not_addresses(self):
        rep = os.path.join(self.d, "r.json")
        rc, _ = self.run_cli("--implemented", self.impl, "--report", rep)
        self.assertEqual(rc, 0)
        with open(rep) as f:
            data = json.load(f)
        self.assertEqual(data["hooks"], 2)
        self.assertNotIn("8000", json.dumps(data))

    def test_refuses_output_inside_git_checkout(self):
        repo = tempfile.mkdtemp()
        subprocess.run(["git", "init", "-q", repo], check=True)
        out = os.path.join(repo, "o.toml")
        rc = m.main(["--symbols", self.csv, "--batch", self.batch, "--out", out])
        self.assertEqual(rc, 2)
        self.assertFalse(os.path.exists(out))


if __name__ == "__main__":
    unittest.main()
