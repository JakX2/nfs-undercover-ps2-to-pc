"""Synthetic parser/guard tests without any original game files."""
import struct
import unittest
from types import SimpleNamespace
from aems_bank import parse_bank, generate, MEM2_BEGIN

BASE = MEM2_BEGIN + 0x10000
# Synthetic callback: li r3,42; blr. No title code or data.
LI, BLR, BCTRL = 0x3860002a, 0x4e800020, 0x4e800421


def decode(word):
    op, fields = {
        LI: ('addi', {'D': 3, 'A': 0, 'simm': 42}),
        BLR: ('bclr', {'LK': 0, 'BO': 20, 'BI': 0}),
        BCTRL: ('bcctr', {'LK': 1, 'BO': 20, 'BI': 0}),
    }.get(word, ('.long', {}))
    return SimpleNamespace(op=op, f=fields)


def fixture(words=(LI, BLR)):
    data = bytearray(0x200)
    for off, val in [(0, 0x41424b43), (4, 0x01010202), (8, 1),
                     (0x14, len(data)), (0x18, 0x180), (0x1c, 0x5c),
                     (0x5c + 0x28, BASE+0xa0)]:
        struct.pack_into('>I', data, off, val)
    for i, word in enumerate(words):
        struct.pack_into('>I', data, 0xa0+4*i, word)
    return data


class FakeEmitter:
    @staticmethod
    def emit(ins, addr, fn):
        if ins.op == 'addi':
            return ['c.r[3] = 42;']
        if ins.op == 'bcctr':
            return [f'{{ c.lr = 0x{addr+4:X}u; ppc_call_indirect(c, c.ctr); }}']
        if ins.op == 'bclr':
            return ['return;']
        raise ValueError('bad opcode')


class BankTests(unittest.TestCase):
    def test_synthetic_callback(self):
        b = parse_bank(fixture(), BASE, decode)
        self.assertEqual(len(b.callbacks), 1)
        self.assertEqual(b.callbacks[0].offset, 0xa0)
        self.assertEqual(len(b.callbacks[0].code), 8)

    def test_exact_metadata_and_code_guard(self):
        cpp = generate([parse_bank(fixture(), BASE, decode)], decode, FakeEmitter)
        self.assertIn('std::memcmp(host(addr)', cpp)
        self.assertIn('ld32(base + 0x84u) == addr', cpp)
        self.assertIn('return false;', cpp)

    def test_indirect_call_uses_actual_guest_lr(self):
        cpp = generate([parse_bank(fixture((BCTRL, BLR)), BASE, decode)], decode, FakeEmitter)
        self.assertIn('c.lr = entry + 0x4u;', cpp)
        self.assertNotIn('c.lr = 0x4u;', cpp)

    def test_unknown_opcode_refused(self):
        with self.assertRaisesRegex(ValueError, 'unsupported callback opcode'):
            parse_bank(fixture((0xffffffff, BLR)), BASE, decode)

    def test_outside_mem2_refused(self):
        with self.assertRaisesRegex(ValueError, 'bank extent'):
            parse_bank(fixture(), 0x80000000, decode)

    def test_pointer_before_record_end_refused(self):
        b = fixture()
        struct.pack_into('>I', b, 0x84, BASE+0x60)
        with self.assertRaisesRegex(ValueError, 'callback offset'):
            parse_bank(b, BASE, decode)

    def test_wrong_version_refused(self):
        b = fixture()
        struct.pack_into('>I', b, 4, 0)
        with self.assertRaisesRegex(ValueError, 'bank format'):
            parse_bank(b, BASE, decode)

    def test_size_mismatch_refused(self):
        with self.assertRaisesRegex(ValueError, 'bank size mismatch'):
            parse_bank(fixture()[:-4], BASE, decode)


if __name__ == '__main__':
    unittest.main()
