"""Owner-local HEROCAR bank experiment; never use as a shipped patch.
Only exact original high-resolution PS2/Wii banks are accepted.
The output replaces the SHARED resource in a separate copy for menu testing.
"""
import argparse
import hashlib
import pathlib
import struct
import subprocess
import tempfile

from vinyl_layout import ps2_indexed_rgba, linear_to_wii_rgba8

WII_SHA = '2370aa1487220e58ad983ea039642b7301df2f950cb8ee15b264c5e5d2abec7f'
PS2_SHA = '39cc19661ff35d0a8afce87f0aa0c51e12ab43cb58ab5cc92a8612f29e1e335e'
KEY = 0xEA79421F
PIXELS = 512 * 512


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def jdlz_encode(data):
    """Small distance-1..16 encoder for bounded texture tiles."""
    require(0 < len(data) <= 32768, 'unsupported block length')
    out = bytearray(b'JDLZ\x02\x10\0\0' + bytes(8))
    pos = n1 = n2 = 0
    while pos < len(data):
        if n1 == 0:
            f1 = len(out)
            out.append(0)
        if n2 == 0:
            f2 = len(out)
            out.append(0)
            n2 = 8
        length = 0
        distance = 0
        limit = min(4098, len(data) - pos)
        for dist in range(1, min(16, pos) + 1):
            if limit < 3 or data[pos] != data[pos-dist]:
                continue
            k = 1
            while k < limit and data[pos+k] == data[pos+k-dist]:
                k += 1
            if k > length:
                length, distance = k, dist
                if k == limit:
                    break
        if length >= 3:
            out[f1] |= 1 << n1
            out[f2] |= 1 << (8-n2)
            k = length - 3
            out.extend((((k >> 8) << 4) | (distance-1), k & 255))
            pos += length
            n2 -= 1
        else:
            out.append(data[pos])
            pos += 1
        n1 = (n1 + 1) % 8
    struct.pack_into('<II', out, 8, len(data), len(out))
    return bytes(out)


def entry(bank, expected_size):
    require(len(bank) >= 0xC88, 'short bank')
    require(struct.unpack_from('<II', bank, 0) == (0xB3300000, len(bank)-8), 'bad root')
    require(struct.unpack_from('<II', bank, 0x38C) == (0x33310003, 87*24), 'bad index')
    rows = [(i, *struct.unpack_from('<6I', bank, i)) for i in range(0x394, 0xBBC, 24)]
    require(len({r[1] for r in rows}) == 87, 'duplicate resource key')
    rows.sort(key=lambda r:r[2])
    for a, b in zip(rows, rows[1:]):
        require(a[2] + a[3] <= b[2], 'overlapping resource')
    for _, _, off, size, _, _, _ in rows:
        require(off >= 0xC88 and off % 64 == 0 and 0 < size <= len(bank)-off, 'bad resource extent')
    target = next((r for r in rows if r[1] == KEY), None)
    require(target is not None, 'missing HEROCAR')
    idx, _, off, packed, decoded, dim, flag = target
    require((decoded, dim, flag) == (expected_size, 512, 0), 'wrong HERO metadata')
    following = next((r[2] for r in rows if r[2] > off), len(bank))
    return idx, off, packed, decoded, following


def decode_resource(bank, record, decode):
    _, off, packed, decoded, _ = record
    out = bytearray(decoded)
    spans = []
    pos = off
    while pos < off+packed:
        require(off+packed-pos >= 40, 'short wrapper')
        magic, n, size, dst, src, reserved = struct.unpack_from('<6I', bank, pos)
        require(magic == 0x55441122 and 0 < n <= 32768 and 40 <= size <= off+packed-pos
                and dst+n <= decoded and src == pos-off and reserved == 0, 'bad wrapper')
        block = decode(bank[pos+24:pos+size])
        require(len(block) == n, 'wrong decoded size')
        spans.append((dst,n))
        out[dst:dst+n] = block
        pos += size
    cursor = 0
    for dst,n in sorted(spans):
        require(dst == cursor, 'overlap or gap')
        cursor += n
    require(cursor == decoded, 'incomplete decoded resource')
    return bytes(out), spans


def make_probe(wii, ps2, decode, mode):
    require(sha(wii) == WII_SHA and sha(ps2) == PS2_SHA, 'original bank SHA256 mismatch')
    wr = entry(wii, PIXELS*4+228)
    pr = entry(ps2, PIXELS+1024+208)
    original, spans = decode_resource(wii, wr, decode)
    source, _ = decode_resource(ps2, pr, decode)
    for raw, offset in [(original, PIXELS*4), (source, PIXELS+1024)]:
        require(struct.unpack_from('<I', raw, offset+12)[0] == KEY
                and raw[offset+89:offset+104] == b'GENERIC_HEROCAR', 'wrong texture name/key')
    rgba = ps2_indexed_rgba(source[:PIXELS], source[PIXELS:PIXELS+1024], 512, 512)
    if mode == 'black':
        rgba = bytearray(rgba)
        for c in range(3):
            rgba[c::4] = bytes(PIXELS)
        rgba = bytes(rgba)
    else:
        require(mode == 'source', 'unknown probe mode')
    decoded = linear_to_wii_rgba8(rgba,512,512) + original[PIXELS*4:]
    # Keep original wrapper ordering, destination sizes, metadata and archive size.
    replacement = bytearray()
    for dst,n in spans:
        block = jdlz_encode(decoded[dst:dst+n])
        require(decode(block) == decoded[dst:dst+n], 'encoder roundtrip failed')
        size = (24 + len(block) + 3) & ~3
        replacement += struct.pack('<6I',0x55441122,n,size,dst,len(replacement),0)
        replacement += block + bytes(size-24-len(block))
    idx,off,packed,_,following = wr
    require(len(replacement) <= following-off, 'replacement exceeds original slot')
    require(not any(wii[off+packed:following]), 'original slot padding not empty')
    result = bytearray(wii)
    struct.pack_into('<I',result,idx+8,len(replacement))
    result[off:following] = replacement + bytes(following-off-len(replacement))
    result = bytes(result)
    check,_ = decode_resource(result,entry(result,len(decoded)),decode)
    require(check == decoded, 'rebuilt resource verification failed')
    require(result[:idx+8] == wii[:idx+8] and result[idx+12:off] == wii[idx+12:off]
            and result[following:] == wii[following:], 'unrelated bank bytes changed')
    return result, len(replacement)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wii', type=pathlib.Path, required=True)
    p.add_argument('--ps2', type=pathlib.Path, required=True)
    p.add_argument('--decoder', type=pathlib.Path, required=True, help='existing ea_resource_cli_v11 executable')
    p.add_argument('--out', type=pathlib.Path, required=True, help='new file, outside original game directory')
    p.add_argument('--mode', choices=['black','source'], required=True)
    a = p.parse_args()
    if a.out.exists():
        p.error('output already exists')
    with tempfile.TemporaryDirectory() as temp:
        src = pathlib.Path(temp)/'block.bin'
        dst = pathlib.Path(temp)/'decoded.bin'
        def decode(block):
            src.write_bytes(block)
            dst.unlink(missing_ok=True)
            subprocess.run([str(a.decoder.resolve()),str(src),str(dst)],check=True,
                           stdout=subprocess.DEVNULL,timeout=10)
            require(dst.stat().st_size <= 32768, 'decoder output too large')
            return dst.read_bytes()
        result, packed = make_probe(a.wii.read_bytes(),a.ps2.read_bytes(),decode,a.mode)
    with a.out.open('xb') as f:
        f.write(result)
    print(f'UC_HERO_PROBE mode={a.mode} packed={packed} size={len(result)} sha256={sha(result)}')
    print('SHARED resource experiment only: use a disposable disc copy, menu test only.')


if __name__ == '__main__':
    main()
