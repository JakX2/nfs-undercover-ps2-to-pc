"""Original-free compiled comparison of the pinned trace gate and candidate."""
import itertools
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from prepare_v419_full_start import TRACE_GATE, TRACE_NEW, patch_trace_transport

# Independently authored CPU/observer and logger counters. No guest code.
PREFIX = r'''
#include <cstdlib>
#include <cstdint>
#include <iostream>
struct CPUContext { unsigned pc=0x1000; };
static unsigned observed=0, logged=0;
namespace undercover::wii::v419 {
inline bool enabled() noexcept {
    static const bool active=[](){
        const char* e=std::getenv("UNDERCOVER_V419_START");
        return e&&e[0]=='1'&&e[1]=='\0';
    }();
    return active;
}
void observe(unsigned, CPUContext&) { ++observed; }
}
namespace nwii::runtime {
'''
SUFFIX = r'''
    ++logged;
}
}
int main() {
    CPUContext ctx;
    if(nwii::runtime::g_trace_calls && ctx.pc==0x1000)
        nwii::runtime::trace_call(0x1000,ctx);
    std::cout << observed << ' ' << logged << '\n';
}
'''


class TransportTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('g++'), 'GCC not available')
    def test_compiled_before_after_environment_matrix(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            original=PREFIX+TRACE_GATE+'\n'+TRACE_NEW+SUFFIX
            corrected=patch_trace_transport(original)
            binaries=[]
            for name,source in (('before',original),('after',corrected)):
                cpp=root/(name+'.cpp')
                exe=root/(name+('.exe' if os.name=='nt' else ''))
                cpp.write_text(source,encoding='utf-8')
                subprocess.run([shutil.which('g++'),'-std=c++20','-Wall',
                                '-Wextra','-Werror',str(cpp),'-o',str(exe)],
                               check=True,timeout=30)
                binaries.append(exe)
            for owner,debug in itertools.product((None,'0','1','10','true'),
                                                 repeat=2):
                with self.subTest(owner=owner,debug=debug):
                    env=os.environ.copy()
                    for key,value in (('UNDERCOVER_V419_START',owner),
                                      ('NWII_TRACE_CALLS',debug)):
                        env.pop(key,None)
                        if value is not None:env[key]=value
                    actual=[tuple(map(int,subprocess.check_output(
                        [str(exe)],env=env,text=True,timeout=5).split()))
                        for exe in binaries]
                    o=owner=='1'
                    d=bool(debug and debug.startswith('1'))
                    self.assertEqual(actual,[
                        (int(o and d),int(not o and d)),
                        (int(o),int(not o and d))])


if __name__ == '__main__':
    unittest.main()
