import contextlib
import io
import json
from pathlib import Path
import unittest
from stage_private_drive import stage_private, KEYS

class PrivateDriveTests(unittest.TestCase):
    def env(self):
        return {KEYS[0]: json.dumps({"type": "service_account",
                                     "token_uri": "https://oauth2.googleapis.com/token",
                                     "private_key": "secret-sentinel"}),
                KEYS[1]: "private-dol-sentinel",
                KEYS[2]: "private-elf-sentinel"}

    def capture(self, env, callback):
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            rc = stage_private(env, Path("private"), callback)
        return rc, log.getvalue()

    def test_missing_credentials_never_calls_download(self):
        rc, log = self.capture({}, lambda *args: self.fail("unexpected download"))
        self.assertEqual(rc, 1)
        self.assertIn("missing_credentials", log)

    def test_refuses_unexpected_endpoint(self):
        env = self.env()
        a = json.loads(env[KEYS[0]])
        a["token_uri"] = "https://example.invalid/token"
        env[KEYS[0]] = json.dumps(a)
        rc, log = self.capture(env, lambda *args: self.fail("unexpected download"))
        self.assertEqual(rc, 1)
        self.assertNotIn("example.invalid", log)

    def test_safe_success_and_redaction(self):
        def fake(account, ids, output):
            self.assertEqual(account["private_key"], "secret-sentinel")
            self.assertEqual(ids["dol"], "private-dol-sentinel")
            self.assertEqual(output, Path("private"))
            print("private diagnostic sentinel")
        rc, log = self.capture(self.env(), fake)
        self.assertEqual(rc, 0)
        self.assertIn("identity=sha256_verified", log)
        self.assertNotIn("sentinel", log)

    def test_permission_failure_does_not_echo_ids(self):
        class HttpError(Exception):
            resp = type("Response", (), {"status": 404})()
        def fake(*args):
            print("private-dol-sentinel")
            raise HttpError("private-elf-sentinel")
        rc, log = self.capture(self.env(), fake)
        self.assertEqual(rc, 1)
        self.assertIn("drive_permission_or_missing_file", log)
        self.assertNotIn("sentinel", log)

if __name__ == "__main__":
    unittest.main()
