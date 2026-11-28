#!/usr/bin/env python3
"""Execute the V778 C++ stage-4 guard against a spent-transfer leaf fixture."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from prepare_v778_transfer_suffix import patch_transfer

HERE = Path(__file__).resolve().parent


def leaf_body(source, name):
    prefix = f"template<class C>void {name}(C& c,uint32_t pc,uint32_t w"
    if source.count(prefix) != 1:
        raise ValueError(f"missing or ambiguous {name} transfer leaf")
    begin = source.index(prefix)
    opening = source.index("{", begin)
    depth = 0
    for pos in range(opening, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return source[begin:pos + 1]
    raise ValueError(f"unclosed transfer leaf: {name}")


PRELUDE = r'''
#include <atomic>
#include <cstdint>
#include <iostream>
#include <stdexcept>
namespace nwii::runtime::hw {
struct SiBinding {
    template<class... A> static bool begin_transfer_device(const A&...) { return true; }
};
inline std::atomic<uint32_t> pi_intsr{}, pi_intmr{};
}
struct Cpu { uint64_t inst_count = 1; };
struct Dummy {};
inline Dummy si_completion_ack_trace, si_transfer_device;
struct Route {
    unsigned phase=4u, saves=0, restores=0, disables=0, irqs=0;
    unsigned stage() const { return phase; }
    bool save_before(Cpu&,uint32_t,uint32_t,Dummy&,Dummy&) { ++saves; return true; }
    bool restore_before(Cpu&,uint32_t,uint32_t,Dummy&,Dummy&) { ++restores; return true; }
    bool disable_before(Cpu&,uint32_t,uint32_t,Dummy&,Dummy&) { ++disables; return true; }
    bool irq_before(Cpu&,uint32_t,uint32_t,Dummy&,Dummy&) { ++irqs; return true; }
    bool handoff_due() const { return false; }
    unsigned channel() const { return 0; }
    bool idle() const { return true; }
};
inline Route route;
inline bool active() { return route.stage()!=0; }
inline bool returned_active() { return route.stage()==4; }
[[noreturn]] void reject(unsigned) { throw std::runtime_error("unexpected leaf refusal"); }
'''

MAIN = r'''
int main() {
    Cpu c{};
    if (!active() || !returned_active()) return 10;
    // Later OS scheduler leaves are unrelated to the finished SI transfer.
    try {
        save_before(c,0,0);
        restore_before(c,0,0);
        disable_before(c,0,0,99);
    } catch (const std::exception&) { return 11; }
    if (route.saves || route.restores || route.disables || route.irqs) return 12;
    route.phase=2;
    save_before(c,0,0);
    restore_before(c,0,0);
    disable_before(c,0,0,1);
    disable_before(c,0,0,3);
    if (route.saves!=1 || route.restores!=1 || route.disables!=1 || route.irqs!=1)
        return 13;
    try { disable_before(c,0,0,2); return 14; } catch(const std::runtime_error&) {}
    route.phase=0;
    try { disable_before(c,0,0,1); return 15; } catch(const std::runtime_error&) {}
    return 0;
}
'''


def program(source):
    return PRELUDE + "\n" + "\n\n".join(leaf_body(source, n) for n in
                                   ("save_before", "restore_before", "disable_before")) + MAIN


class SpentTransferLeafTest(unittest.TestCase):
    def test_completed_route_guard_compiles_and_executes(self):
        cxx = shutil.which("g++") or shutil.which("clang++")
        if not cxx:
            self.skipTest("GCC/Clang unavailable; C++ transfer-leaf probe requires a compiler")
        base = (HERE / "wii_transfer_return_binding_v777.h").read_text()
        fixed = patch_transfer(base)
        for name in ("save_before", "restore_before", "disable_before"):
            self.assertIn("if(returned_active())return;", leaf_body(fixed, name))
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            src, exe = td / "transfer_leaf.cpp", td / "transfer_leaf.exe"
            for version, text, expect in (("baseline",base,False), ("fixed",fixed,True)):
                with self.subTest(version=version):
                    src.write_text(program(text))
                    result = subprocess.run(
                        [cxx,"-std=c++20","-O0","-Wno-unused-parameter",str(src),"-o",str(exe)],
                        capture_output=True,text=True,timeout=30)
                    self.assertEqual(result.returncode,0,result.stderr[-2000:])
                    run = subprocess.run([str(exe)],capture_output=True,text=True,timeout=10)
                    self.assertEqual(run.returncode == 0,expect,run.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
