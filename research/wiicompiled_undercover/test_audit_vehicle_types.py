import struct
import unittest
from audit_vehicle_types import parse_types, TABLE, STRIDE


def chunk(kind, raw=b""):
    return struct.pack("<II", kind, len(raw)) + raw


def record(name, type_id, category):
    raw = bytearray(STRIDE)
    encoded = name.encode("ascii")
    raw[:len(encoded)] = encoded
    raw[16:16+len(encoded)] = encoded
    path = b"CARS\\" + encoded + b"\\GEOMETRY.BIN"
    raw[32:32+len(path)] = path
    struct.pack_into("<II", raw, 0x90, type_id, category)
    return raw


def fixture(*records):
    return chunk(0) + chunk(TABLE, b"\x11" * 8 + b"".join(records)) + chunk(0)


class TypeTests(unittest.TestCase):
    def test_valid(self):
        rows = parse_types(fixture(record("TEST", 0, 0), record("TEST2", 1, 2)))
        self.assertEqual(rows, [dict(id=0, name="TEST", category=0, geometry="CARS\\TEST\\GEOMETRY.BIN"),
                                dict(id=1, name="TEST2", category=2, geometry="CARS\\TEST2\\GEOMETRY.BIN")])

    def test_extents(self):
        data = fixture(record("TEST", 0, 1))
        for cut in (0, 7, 15, 23, len(data)//2, len(data)-1):
            with self.assertRaises(ValueError):
                parse_types(data[:cut])

    def test_duplicate_and_missing_table(self):
        for data in (chunk(0), fixture(record("TEST", 0, 1))*2):
            with self.assertRaises(ValueError):
                parse_types(data)

    def test_record_validation(self):
        for offset, value in ((0, 0), (16, 65), (32, 65), (0x90, 1), (0x94, 3), (15, 65)):
            raw = record("TEST", 0, 1)
            raw[offset] = value
            with self.assertRaises(ValueError):
                parse_types(fixture(raw))
        with self.assertRaises(ValueError):
            parse_types(fixture(record("TEST", 0, 0), record("TEST", 1, 1)))

    def test_invalid_padding_and_stride(self):
        for raw in (b"\0"*8 + record("TEST", 0, 0), b"\x11"*8 + record("TEST", 0, 0)[:-1]):
            with self.assertRaises(ValueError):
                parse_types(chunk(TABLE, raw))


if __name__ == "__main__":
    unittest.main()
