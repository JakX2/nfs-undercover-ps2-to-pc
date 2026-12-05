import struct
import unittest
from audit_vehicle_geometry import audit, name_hash


def chunk(kind, payload=b""):
    return struct.pack("<II", kind, len(payload)) + payload


def model(name):
    return chunk(0x80134010, chunk(0x134011, name.encode("ascii") + b"\0"))


def wrapper(raw, dest, rel):
    return (struct.pack("<6I", 0x55441122, len(raw), 40+len(raw), dest, rel, 0)
            + b"RAWW\x01\x10\0\0" + struct.pack("<II", len(raw), len(raw)) + raw)


def fixture(indexed, name="TEST_KIT00_BODY_B"):
    raw = model(name)
    h = name_hash(name)
    hashes = chunk(0x134003, struct.pack("<2I", h, 0))
    if indexed:
        split = len(raw)//2
        first = wrapper(raw[split:], split, 0)
        stored = first + wrapper(raw[:split], 0, len(first))
        offset = 24 + len(hashes) + 32
        table = chunk(0x134004, struct.pack("<6I", h, offset, len(stored), len(raw), 0, 0))
    else:
        table, stored = b"", raw
    return chunk(0x80134000, chunk(0) + chunk(0x80134001, hashes+table) + stored) + chunk(0, b"\0"*8)


class AuditTests(unittest.TestCase):
    def test_hash(self):
        self.assertEqual(name_hash("copmidsize_kit00_damage0_body_b"), 0x4B103019)

    def test_raw(self):
        row, = audit(fixture(False), "TEST")
        self.assertEqual(row["name"], "TEST_KIT00_BODY_B")
        self.assertEqual(row["name_provenance"], "raw_verified")
        self.assertEqual(row["storage"], "raw")

    def test_indexed_out_of_order(self):
        row, = audit(fixture(True), "TEST")
        self.assertEqual(row["blocks"], 2)
        self.assertEqual(row["decoded_bytes"], len(model("TEST_KIT00_BODY_B")))
        self.assertIsNone(row["name"])
        self.assertEqual(row["hash_candidates"], ["TEST_KIT00_BODY_B"])

    def test_bad_extent(self):
        for data in (fixture(True), fixture(False)):
            for cut in (0, 7, 23, len(data)//2, len(data)-1):
                with self.assertRaises(ValueError):
                    audit(data[:cut], "TEST")

    def test_bad_hash(self):
        data = bytearray(fixture(False))
        struct.pack_into("<I", data, 32, 123)
        with self.assertRaises(ValueError):
            audit(data, "TEST")

    def test_wrappers(self):
        data = fixture(True)
        offset = data.index(b"\x22\x11\x44\x55")
        for field, value in ((0, 0), (4, 0), (8, 24), (12, 0), (16, 1), (32, 0), (36, 0)):
            bad = bytearray(data)
            struct.pack_into("<I", bad, offset+field, value)
            with self.assertRaises(ValueError, msg=str(field)):
                audit(bad, "TEST")

    def test_tail(self):
        with self.assertRaises(ValueError):
            audit(fixture(False)+chunk(123), "TEST")


if __name__ == "__main__":
    unittest.main()
