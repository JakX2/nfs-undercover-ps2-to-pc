"""Synthetic offline relocation and generator regression tests."""
import struct
import unittest
from types import SimpleNamespace
from aems_bank import generate, MEM2_BEGIN
from aems_offline import relocate_raw, header_at

LIS, ORI, BLR = 0x3d800000, 0x618c0001, 0x4e800020


def raw_bank():
    b = bytearray(0x200)
    for off, val in [(0, 0x41424b43), (4, 0x01010202), (8, 1),
                     (0x14, len(b)), (0x18, 0x100), (0x1c, 0x5c),
                     (0x30, 0x180), (0x34, 0x188), (0x84, 0xa0),
                     (0xa0, LIS), (0xa4, ORI), (0xa8, BLR),
                     (0x180, 1), (0x184, 0xa2)]:
        struct.pack_into('>I', b, off, val)
    return b


def decode(w):
    if w >> 26 == 15:
        return SimpleNamespace(op='addis', f={})
    if w >> 26 == 24:
        return SimpleNamespace(op='ori', f={})
    if w == BLR:
        return SimpleNamespace(op='bclr', f={'BO':20, 'BI':0, 'LK':0})
    return SimpleNamespace(op='.long', f={})


class Emitter:
    @staticmethod
    def emit(ins, addr, fn):
        return ['return;' if ins.op == 'bclr' else '(void)c;']


class OfflineTests(unittest.TestCase):
    def test_exact_import_and_offset(self):
        raw = raw_bank()
        original = bytes(raw)
        bank, count = relocate_raw(raw, [0, 0x81234568], decode)
        self.assertEqual(bytes(raw), original)
        self.assertEqual(count, 1)
        self.assertEqual(bank.callbacks[0].offset, 0xa0)
        self.assertEqual(bank.callbacks[0].code,
                         struct.pack('>III', 0x3d808123, 0x618c4568, BLR))

    def test_import_bounds(self):
        with self.assertRaisesRegex(ValueError, 'import index'):
            relocate_raw(raw_bank(), [0], decode)

    def test_wrong_opcode(self):
        b = raw_bank()
        struct.pack_into('>I', b, 0xa0, 0x38600000)
        with self.assertRaisesRegex(ValueError, 'fixup instructions'):
            relocate_raw(b, [0, 0x81234568], decode)

    def test_wrong_fixup_extent(self):
        b = raw_bank()
        struct.pack_into('>I', b, 0x180, 2)
        with self.assertRaisesRegex(ValueError, 'fixup count'):
            relocate_raw(b, [0, 0x81234568], decode)

    def test_truncated_header(self):
        self.assertIsNone(header_at(raw_bank()[:-1], 0))

    def test_deduplicate_native_body_keep_guards(self):
        bank, _ = relocate_raw(raw_bank(), [0, 0x81234568], decode)
        cpp = generate([bank, bank], decode, Emitter)
        self.assertEqual(cpp.count('static void bank_'), 1)
        self.assertEqual(cpp.count('std::memcmp(host(addr)'), 2)
        self.assertEqual(cpp.count('bank_0_cb_0(c, addr); return true;'), 2)


if __name__ == '__main__':
    unittest.main()
