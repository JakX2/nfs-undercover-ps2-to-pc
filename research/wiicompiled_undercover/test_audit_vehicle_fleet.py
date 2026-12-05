import copy
import unittest
from audit_vehicle_geometry import name_hash
from audit_vehicle_fleet import join, available


def record(name, raw=False, size=32):
    return dict(hash=f"{name_hash(name):08X}", decoded_bytes=size,
                name=name if raw else None, name_provenance="raw_verified" if raw else "unresolved",
                storage="raw" if raw else "wrapped")


def types():
    return [dict(id=0, name="TEST", category=0, geometry="CARS\\TEST\\GEOMETRY.BIN")]


def fixture():
    return dict(errors=[], containers=[dict(entry="CARS/TEST/GEOMETRY.BIN", models=[
        record("TEST_KIT00_BODY_A", True, 128), record("TEST_KIT00_BODY_C", False, 64)]),
        dict(entry="WHEELS/GEOMETRY.BIN", models=[record("SHARED_WHEEL_A", True)])])


class FleetTests(unittest.TestCase):
    def test_join_and_gaps(self):
        j = join(types(), fixture())
        self.assertEqual(j["unmatched_types"], [])
        self.assertEqual(j["extra_families"], ["WHEELS"])
        self.assertEqual((j["matched_records"], j["total_records"]), (2, 3))
        r, = j["vehicles"]
        self.assertTrue(available(r, "KIT00_BODY", "A"))
        self.assertFalse(available(r, "KIT00_BODY", "B"))
        self.assertTrue(available(r, "KIT00_BODY", "C"))
        self.assertEqual(r["families"]["KIT00_BODY"]["A"]["evidence"], "raw_verified")
        self.assertEqual(r["families"]["KIT00_BODY"]["C"]["evidence"], "hash_only")
        self.assertEqual(r["families"]["KIT00_BODY"]["A"]["decoded_bytes"], 128)

    def test_unmatched(self):
        j = fixture()
        j["containers"].pop(0)
        self.assertEqual(join(types(), j)["unmatched_types"], [0])

    def test_duplicate_family(self):
        j = fixture()
        j["containers"].append(dict(entry="other/test/GEOMETRY.BIN", models=[]))
        with self.assertRaises(ValueError):
            join(types(), j)

    def test_duplicate_hash_and_bad_metadata(self):
        for field, value in (("hash", "garbage"), ("decoded_bytes", -1), ("name", "NOT_TEST"),
                             ("name_provenance", "unresolved"), ("storage", "wrapped")):
            j = fixture()
            j["containers"][0]["models"][0][field] = value
            with self.assertRaises(ValueError):
                join(types(), j)
        j = fixture()
        j["containers"][0]["models"].append(copy.deepcopy(j["containers"][0]["models"][0]))
        with self.assertRaises(ValueError):
            join(types(), j)

    def test_type_metadata(self):
        for field, value in (("id", 2), ("category", 3), ("name", "OTHER"), ("geometry", "OTHER")):
            t = types()
            t[0][field] = value
            with self.assertRaises(ValueError):
                join(t, fixture())

    def test_incomplete_inventory(self):
        j = fixture()
        j["errors"] = [dict(entry="BAD")]
        with self.assertRaises(ValueError):
            join(types(), j)

    def test_path_normalization(self):
        j = fixture()
        j["containers"][0]["entry"] = "private\\test\\geometry.bin"
        self.assertEqual(join(types(), j)["unmatched_types"], [])


if __name__ == "__main__":
    unittest.main()
