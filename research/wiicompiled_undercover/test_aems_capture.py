"""Exercise the capture hook with a synthetic resolver and private temp files."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from aems_bank import parse_bank
from test_aems_bank import decode

HEADER = r'''
#pragma once
#include <cstdint>
#include <stdexcept>
struct PPCContext { uint32_t r[32]{}; };
using PPCFunc = void (*)(PPCContext&);
PPCFunc ppc_hook(const char*, PPCFunc);
unsigned char* host(uint32_t);
uint32_t ld32(uint32_t);
inline void rt_log(const char*, ...) {}
[[noreturn]] inline void rt_die(const char* msg) { throw std::runtime_error(msg); }
struct RtGameLayer { RtGameLayer(const char*, void (*)()) {} };
'''
HARNESS = r'''
#include "aems_capture.cpp"
static unsigned char bank[0x200];
static unsigned calls;
constexpr uint32_t test_base=0x90010000;
unsigned char* host(uint32_t a) { return bank+a-test_base; }
uint32_t ld32(uint32_t a) {
    const auto* p=host(a);
    return uint32_t(p[0])<<24 | uint32_t(p[1])<<16 | uint32_t(p[2])<<8 | p[3];
}
void st32(unsigned a, uint32_t v) {
    for (unsigned i=0;i<4;i++) bank[a+i]=v>>(24-8*i);
}
void resolve(PPCContext&) { ++calls; }
PPCFunc ppc_hook(const char*, PPCFunc) { return resolve; }
int main(int argc, char** argv) {
    capture_directory=argv[1]; original_resolver=resolve;
    st32(0,0x41424b43); st32(4,0x01010202); st32(8,1);
    st32(0x14,sizeof bank); st32(0x18,0x180); st32(0x1c,0x5c);
    st32(0x84,test_base+0xa0); st32(0xa0,0x3860002a); st32(0xa4,0x4e800020);
    PPCContext c{}; c.r[3]=test_base;
    if (argc>2) {
        try { capture_resolved(c); } catch (const std::runtime_error&) { return 0; }
        return 2;
    }
    capture_resolved(c); capture_resolved(c);
    bank[0x1ff]=1;
    capture_resolved(c); capture_resolved(c);
    return calls==4 ? 0 : 1;
}
'''


class CaptureTests(unittest.TestCase):
    def test_address_reuse_and_collision(self):
        compiler = shutil.which(os.environ.get('CXX', 'clang++')) or shutil.which('c++')
        if not compiler:
            self.skipTest('C++ compiler unavailable')
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'rt.h').write_text(HEADER)
            (p/'main.cpp').write_text(HARNESS)
            shutil.copyfile(Path(__file__).with_name('aems_capture.cpp'), p/'aems_capture.cpp')
            exe = p/'test.exe'
            subprocess.run([compiler, '-std=c++17', '-O2', str(p/'main.cpp'),
                            '-o', str(exe)], check=True, capture_output=True)
            out = p/'banks'
            out.mkdir()
            subprocess.run([str(exe), str(out)], check=True, capture_output=True)
            files = sorted(out.glob('bank-90010000-*.private.bin'))
            self.assertEqual(len(files), 2)
            contents = {f.read_bytes()[-1]: f for f in files}
            self.assertEqual(set(contents), {0, 1})
            for f in files:
                self.assertRegex(f.name, r'^bank-90010000-[0-9A-F]{16}\.private\.bin$')
                self.assertEqual(len(parse_bank(f.read_bytes(), 0x90010000, decode).callbacks), 1)
            first = contents[0]
            corrupted = bytearray(first.read_bytes())
            corrupted[-1] = 2
            first.write_bytes(corrupted)
            subprocess.run([str(exe), str(out), 'collision'], check=True, capture_output=True)
            self.assertEqual(first.read_bytes(), corrupted)
            self.assertEqual(len(list(out.iterdir())), 2)


if __name__ == '__main__':
    unittest.main()
