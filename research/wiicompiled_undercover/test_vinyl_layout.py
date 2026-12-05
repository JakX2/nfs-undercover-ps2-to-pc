import random
import unittest
from vinyl_layout import linear_to_wii_rgba8, wii_rgba8_to_linear, ps2_indexed_rgba


class VinylLayoutTests(unittest.TestCase):
    def test_roundtrip(self):
        rng = random.Random(12)
        for w, h in [(4, 4), (8, 12), (16, 16), (256, 256), (512, 512)]:
            rgba = rng.randbytes(w * h * 4)
            self.assertEqual(wii_rgba8_to_linear(linear_to_wii_rgba8(rgba, w, h), w, h), rgba)

    def test_tile_planes(self):
        rgba = bytes([1, 2, 3, 4] * 16)
        self.assertEqual(linear_to_wii_rgba8(rgba, 4, 4), bytes([4, 1] * 16 + [2, 3] * 16))

    def test_palette_permutation_and_alpha(self):
        pal = bytes(v for j in range(256) for v in (j, 0, 0, 128))
        self.assertEqual(ps2_indexed_rgba(bytes([8] * 256), pal, 16, 16), bytes([16, 0, 0, 255] * 256))
        self.assertEqual(ps2_indexed_rgba(bytes([16] * 256), pal, 16, 16), bytes([8, 0, 0, 255] * 256))
        indices = bytes(range(256))
        self.assertEqual(sorted(ps2_indexed_rgba(indices, pal, 16, 16)[::4]), list(range(256)))

    def test_invalid(self):
        for func, args in [(ps2_indexed_rgba, (b'', b'', 16, 16)),
                           (wii_rgba8_to_linear, (b'', 4, 4)),
                           (linear_to_wii_rgba8, (b'', 0, 4)),
                           (ps2_indexed_rgba, (b'', b'', 1025, 16))]:
            with self.assertRaises(ValueError):
                func(*args)


if __name__ == '__main__':
    unittest.main()
