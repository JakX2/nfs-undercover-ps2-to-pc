"""Owner-local texture layout helpers; no original game assets included.
Input is an already decompressed texture pixel plane, not a TPK archive.
PS2 PSMT8/CSM1 interpretation is a research candidate, not a runtime patch.
"""


def _check_size(width, height, tile):
    if not (isinstance(width, int) and isinstance(height, int)
            and 0 < width <= 1024 and 0 < height <= 1024
            and width % tile == 0 and height % tile == 0):
        raise ValueError("unsupported dimensions")


def ps2_indexed_rgba(indices, palette, width, height):
    _check_size(width, height, 16)
    if len(indices) != width * height or len(palette) != 1024:
        raise ValueError("incorrect index or palette length")
    out = bytearray(width * height * 4)
    for y in range(height):
        for x in range(width):
            block = (y & ~15) * width + (x & ~15) * 2
            swap = (((y + 2) >> 2) & 1) * 4
            pos_y = (((y & ~3) >> 1) + (y & 1)) & 7
            column = pos_y * width * 2 + ((x + swap) & 7) * 4
            byte = ((y >> 1) & 1) + ((x >> 2) & 2)
            i = indices[block + column + byte]
            j = (i & ~24) | ((i & 8) << 1) | ((i & 16) >> 1)
            r, g, b, a = palette[j * 4:j * 4 + 4]
            p = (y * width + x) * 4
            out[p:p + 4] = bytes((r, g, b, min(255, a * 2)))
    return bytes(out)


def wii_rgba8_to_linear(tiled, width, height):
    _check_size(width, height, 4)
    if len(tiled) != width * height * 4:
        raise ValueError("incorrect tiled data length")
    out = bytearray(len(tiled))
    for y in range(height):
        for x in range(width):
            tile = ((y // 4) * (width // 4) + x // 4) * 64
            q = ((y % 4) * 4 + x % 4) * 2
            p = (y * width + x) * 4
            a, r = tiled[tile + q:tile + q + 2]
            g, b = tiled[tile + 32 + q:tile + 34 + q]
            out[p:p + 4] = bytes((r, g, b, a))
    return bytes(out)


def linear_to_wii_rgba8(rgba, width, height):
    _check_size(width, height, 4)
    if len(rgba) != width * height * 4:
        raise ValueError("incorrect RGBA data length")
    out = bytearray(len(rgba))
    for y in range(height):
        for x in range(width):
            tile = ((y // 4) * (width // 4) + x // 4) * 64
            q = ((y % 4) * 4 + x % 4) * 2
            p = (y * width + x) * 4
            r, g, b, a = rgba[p:p + 4]
            out[tile + q:tile + q + 2] = bytes((a, r))
            out[tile + 32 + q:tile + 34 + q] = bytes((g, b))
    return bytes(out)
