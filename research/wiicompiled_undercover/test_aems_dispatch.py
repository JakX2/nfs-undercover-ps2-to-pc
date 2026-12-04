"""Compile and execute generated guards using synthetic guest memory."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from aems_bank import generate, parse_bank
from test_aems_bank import BASE, BLR, BCTRL, decode, fixture, FakeEmitter

HEADER = r'''
#pragma once
#include <cstdint>
#include <cstdlib>
struct PPCContext { uint32_t r[32]{}, lr{}, ctr{}; };
unsigned char* host(uint32_t addr);
uint32_t ld32(uint32_t addr);
uint16_t ld16(uint32_t addr);
void ppc_call_indirect(PPCContext&, uint32_t);
'''
HARNESS = r'''
#include "rt.h"
#include <vector>
static std::vector<unsigned char> mem(0x4000000);
unsigned char* host(uint32_t addr) {
    if (addr < 0x90000000 || addr >= 0x94000000) std::abort();
    return mem.data() + (addr - 0x90000000);
}
uint16_t ld16(uint32_t a) { return uint16_t(host(a)[0] << 8 | host(a+1)[0]); }
uint32_t ld32(uint32_t a) { return uint32_t(ld16(a)) << 16 | ld16(a+2); }
void st32(uint32_t a, uint32_t v) {
    for (unsigned i=0; i<4; ++i) *host(a+i) = v >> (24-8*i);
}
uint32_t seen_lr;
void ppc_call_indirect(PPCContext& c, uint32_t) { seen_lr=c.lr; c.r[3]=77; }
extern bool uc_aems_dispatch(PPCContext&, uint32_t);
int main(int argc, char**) {
    const uint32_t base=0x90020000, entry=base+0xa0;
    st32(base,0x41424b43); st32(base+4,0x01010202); st32(base+8,1);
    st32(base+0x14,0x300); st32(base+0x18,0x180); st32(base+0x1c,0x5c);
    st32(base+0x84,entry); st32(entry,0x4e800421); st32(entry+4,0x4e800020);
    PPCContext c{};
    if (!uc_aems_dispatch(c,entry) || c.r[3]!=77 || seen_lr!=entry+4) return 1;
    st32(base+0x14,0x190);
    if (!uc_aems_dispatch(c,entry)) return 2;
    if (argc==1) return 0;
    st32(base+0x14,0x17f); if (uc_aems_dispatch(c,entry)) return 3;
    st32(base+0x14,0x4000000); if (uc_aems_dispatch(c,entry)) return 4;
    st32(base+0x14,0x1000001); if (uc_aems_dispatch(c,entry)) return 5;
    st32(base+0x14,0x300); st32(entry+4,0); if (uc_aems_dispatch(c,entry)) return 6;
    st32(entry+4,0x4e800020); st32(base+0x84,entry+4);
    if (uc_aems_dispatch(c,entry)) return 7;
    if (uc_aems_dispatch(c,0x93fffffc) || uc_aems_dispatch(c,entry+1)) return 8;
    return 0;
}
'''


class NativeDispatchTests(unittest.TestCase):
    def test_live_size_and_miss_only_logging(self):
        compiler = shutil.which(os.environ.get('CXX', 'clang++')) or shutil.which('c++')
        if not compiler:
            self.skipTest('C++ compiler unavailable')
        banks = [parse_bank(fixture(), BASE, decode),
                 parse_bank(fixture((BCTRL, BLR)), BASE, decode)]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'rt.h').write_text(HEADER)
            (p/'main.cpp').write_text(HARNESS)
            (p/'native.cpp').write_text(generate(banks, decode, FakeEmitter))
            exe = p/'test.exe'
            subprocess.run([compiler, '-std=c++17', '-O2', str(p/'native.cpp'),
                            str(p/'main.cpp'), '-o', str(exe)], check=True, capture_output=True)
            env = dict(os.environ, UC_AEMS_DEBUG='1')
            ok = subprocess.run([str(exe)], env=env, check=True, capture_output=True)
            self.assertEqual(ok.stderr, b'')
            bad = subprocess.run([str(exe), 'miss'], env=env, check=True, capture_output=True)
            self.assertEqual(bad.stderr.count(b'unhandled'), 6)
            self.assertIn(b'size=0', bad.stderr)
            self.assertIn(b'classptr=0', bad.stderr)
            self.assertIn(b'bytes=0', bad.stderr)
            quiet = subprocess.run([str(exe), 'miss'], env=dict(env, UC_AEMS_DEBUG='0'),
                                   check=True, capture_output=True)
            self.assertEqual(quiet.stderr, b'')


if __name__ == '__main__':
    unittest.main()
