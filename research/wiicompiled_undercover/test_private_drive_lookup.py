import tempfile
from pathlib import Path
import unittest
from private_drive_lookup import DriveLookupError, resolve_original_ids, stage_with_lookup

EXPECTED = {'dol': ('a.dol', 4, 'sha-a'), 'elf': ('b.elf', 8, 'sha-b')}


class API:
    def __init__(self, rows):
        self.rows = rows
        self.queries = []

    def files(self):
        return self

    def list(self, **args):
        self.queries.append(args)
        self.args = args
        return self

    def execute(self, **kwargs):
        return {'files': self.rows}


def row(kind, id):
    name, size, digest = EXPECTED[kind]
    return dict(id=id, name=name, size=str(size), sha256Checksum=digest,
                mimeType='application/octet-stream')


class LookupTests(unittest.TestCase):
    def test_exact_metadata_and_no_unrelated_queries(self):
        wrong = row('dol', 'wrong')
        wrong['sha256Checksum'] = 'mismatch'
        api = API([wrong, row('dol', 'a'), row('elf', 'b')])
        self.assertEqual(resolve_original_ids(api, EXPECTED), {'dol': 'a', 'elf': 'b'})
        self.assertEqual([x['q'] for x in api.queries],
                         ["name = 'a.dol' and trashed = false", "name = 'b.elf' and trashed = false"])

    def test_duplicates_refused(self):
        with self.assertRaises(DriveLookupError):
            resolve_original_ids(API([row('dol', 'a'), row('dol', 'other')]), EXPECTED)

    def test_no_match_refused(self):
        with self.assertRaises(DriveLookupError):
            resolve_original_ids(API([]), EXPECTED)

    def test_stale_id_fallback(self):
        class Gone(Exception):
            resp = type('Response', (), {'status': 404})()
        calls = []
        def stage(service, ids, output):
            calls.append(ids)
            if ids['dol'] == 'stale':
                raise Gone()
        with tempfile.TemporaryDirectory() as d:
            stage_with_lookup(API([row('dol', 'a'), row('elf', 'b')]),
                              {'dol': 'stale', 'elf': 'stale2'}, Path(d) / 'new', stage, EXPECTED)
        self.assertEqual(calls, [{'dol': 'stale', 'elf': 'stale2'}, {'dol': 'a', 'elf': 'b'}])

    def test_digest_failure_not_bypassed(self):
        api = API([])
        def stage(*args):
            raise ValueError('digest mismatch')
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                stage_with_lookup(api, {'dol': 'a', 'elf': 'b'}, Path(d) / 'new', stage, EXPECTED)
        self.assertEqual(api.queries, [])

    def test_missing_ids_can_use_exact_lookup(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            stage_with_lookup(API([row('dol', 'a'), row('elf', 'b')]), {}, Path(d) / 'new',
                              lambda service, ids, output: calls.append(ids), EXPECTED)
        self.assertEqual(calls, [{'dol': 'a', 'elf': 'b'}])


if __name__ == '__main__':
    unittest.main()
