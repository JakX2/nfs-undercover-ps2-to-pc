#!/usr/bin/env python3
"""Compile the actual V922 vector callback branch with synthetic host state."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent

PRE=r'''
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string_view>
namespace undercover::wii {
struct Cpu {uint64_t inst_count=100;uint32_t pc=0x80000500u;bool held=true,progress=true;};
namespace v850 {template<class C>bool held(const C& c){return c.held;}}
namespace v922 {
struct Route {unsigned phase=3;unsigned stage()const{return phase;}unsigned visits()const{return 86;}};
inline Route route;
struct Reentry {
    unsigned phase=1;
    unsigned stage()const{return phase;}
    bool outer_poll(Cpu& c,uint32_t cause,uint32_t mask,bool held){
        if(phase!=1||!held||cause!=8u||mask!=8u||
           c.inst_count!=100u||c.pc!=0x80000500u)return false;
        phase=2;return true;
    }
    bool vector_entry(Cpu& c,uint32_t pc,uint32_t cause,uint32_t mask,bool held){
        if(phase!=2||!held||cause!=8u||mask!=8u||
           c.inst_count!=100u||c.pc!=0x80000500u||pc!=0x80000500u)return false;
        phase=3;return true;
    }
};
inline Reentry reentry;
inline bool pending=true;
inline bool pending_enabled(){return pending;}
inline uint32_t cause(){return 8u;}
inline uint32_t mask(){return 8u;}
struct Transfer{bool valid=true;bool after_return_at(uint64_t){return valid;}};
inline Transfer si_transfer_device;
inline bool observe_completed_callback_dispatch(Transfer& d,uint64_t){return d.valid;}
namespace v861{
struct Device{
    bool good=true;
    unsigned dispatch_calls=0;
    bool held()const{return good;}
    bool observe_dispatch(uint64_t){++dispatch_calls;return false;}
    bool observe(uint64_t){return false;}
};
inline Device device;
inline bool active(){return true;}
}
[[noreturn]]inline void reject(unsigned kind){
    std::cout<<"V922_IRQ_RETURN_INVALID kind="<<kind<<std::endl;std::_Exit(126);
}
'''
POST=r'''
    std::_Exit(111);
}
}
}
int main(int argc,char** argv){
    if(argc!=2)return 2;
    using namespace undercover::wii;
    const std::string_view mode=argv[1];
    Cpu c;
    if(mode=="already-polled")v922::reentry.phase=2;
    if(mode=="wrong-tick")++c.inst_count;
    if(mode=="wrong-pc")c.pc^=4u;
    if(mode=="not-held")c.held=false;
    if(mode=="bad-transfer")v922::si_transfer_device.valid=false;
    if(mode=="bad-wireless")v922::v861::device.good=false;
    if(mode=="bad-second-vector"){v922::reentry.phase=2;v922::route.phase=2;}
    if(mode=="wrong-route")v922::route.phase=2;
    if(mode=="not-pending")v922::pending=false;
    if(mode=="no-reentry")v922::reentry.phase=0;
    if(mode=="ordinary-edge"){
        if(v922::advance(c,true)||v922::v861::device.dispatch_calls!=1u)return 121;
        return 0;
    }
    v922::observe(0x80000500u,c);
    return 222;
}
'''

def observer():
    content=(HERE/"wii_live_irq_return_binding_v922.h").read_text()
    begin="template<class C>void observe(uint32_t pc,C& c){"
    assert content.count(begin)==1
    tail=content.split(begin,1)[1]
    end="    if(route.stage()==4u){"
    assert tail.count(end)==1
    branch=tail.split(end,1)[0]
    advance=content[content.index("template<class C>bool advance("):
                    content.index("template<class C>void begin(")]
    assert branch.startswith("\n    if(reentry.stage()){")
    assert branch.count("reentry.outer_poll(")==1
    assert branch.count("reentry.vector_entry(")==1
    return advance+"\ntemplate<class C>void observe(uint32_t pc,C& c){"+branch

class DirectVector(unittest.TestCase):
    def test_native_callback_order_and_negative_cases(self):
        compiler=shutil.which("g++") or shutil.which("clang++")
        if compiler is None:
            self.skipTest("C++ compiler unavailable")
        with tempfile.TemporaryDirectory() as td:
            td=Path(td)
            src,exe=td/"dispatch.cpp",td/"dispatch.exe"
            src.write_text(PRE+observer()+POST,encoding="utf-8")
            built=subprocess.run([compiler,"-std=c++20","-O1","-Wall",
                                  "-Wextra","-Werror",str(src),"-o",str(exe)],
                                 capture_output=True,text=True,timeout=30)
            self.assertEqual(built.returncode,0,built.stderr[-3000:])
            for mode in ("direct","already-polled","wrong-tick","wrong-pc",
                         "not-held","bad-transfer","bad-wireless","wrong-route",
                         "not-pending","bad-second-vector","ordinary-edge","no-reentry"):
                with self.subTest(mode=mode):
                    run=subprocess.run([str(exe),mode],capture_output=True,
                                       text=True,timeout=10)
                    if mode in ("direct","already-polled"):
                        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
                        self.assertIn("V932_REENTRY_RESULT native_rfi=1",run.stdout)
                        self.assertEqual(run.stdout.count("V932_REENTRY_POLL"),
                                         int(mode=="direct"))
                    elif mode=="ordinary-edge":
                        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
                    elif mode=="no-reentry":
                        self.assertEqual(run.returncode,111,run.stdout+run.stderr)
                    else:
                        self.assertEqual(run.returncode,126,run.stdout+run.stderr)
                        self.assertIn("V922_IRQ_RETURN_INVALID kind=4",run.stdout)
                        self.assertNotIn("V932_REENTRY_RESULT",run.stdout)

if __name__=="__main__":
    unittest.main()
