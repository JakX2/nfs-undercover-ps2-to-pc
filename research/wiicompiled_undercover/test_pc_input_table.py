import struct
import unittest
from pc_input_table import Dol, describe, TABLE, PROMPT_BASE, JUMP_TABLE


def fixture():
    start = TABLE
    size = JUMP_TABLE + 216 - start
    data = bytearray(0x100 + size)
    for off, value in ((0x1C, 0x100), (0x64, start), (0xAC, size)):
        struct.pack_into('>I', data, off, value)
    def put(addr, *values):
        struct.pack_into('>'+'I'*len(values), data, 0x100+addr-start, *values)
    put(TABLE, 2, 2, 0x1234, 0x10, 2, 1, 0x1235, 0x100000, 2, 1, 0x1236, 0x100001, 0, 0, 0, 0)
    put(JUMP_TABLE, *([0x802CDF18]*54))
    for i in range(7):
        off=0x100+PROMPT_BASE+16*i-start
        data[off:off+2] = b'X\0'
    return data


class Tests(unittest.TestCase):
    def test_extract(self):
        result = describe(Dol(fixture()))
        for name in ('classic_mask', 'right_trigger', 'left_trigger', 'Prompt categories'):
            self.assertIn(name, result)
    def test_reject_bad_jump_table(self):
        data = fixture()
        struct.pack_into('>I', data, 0x100+JUMP_TABLE-TABLE, 0)
        with self.assertRaises(ValueError):
            describe(Dol(data))
    def test_bounds(self):
        with self.assertRaises(ValueError):
            Dol(fixture()[:-1])
        with self.assertRaises(ValueError):
            Dol(fixture()).read(TABLE-1, 4)
    def test_no_sentinel(self):
        data=fixture()
        for i in range(512):
            struct.pack_into('>4I',data,0x100+16*i,2,2,1,1)
        with self.assertRaisesRegex(ValueError,'sentinel'):
            describe(Dol(data))


if __name__ == '__main__':
    unittest.main()
