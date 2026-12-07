#include "pc_mw_bindings.h"
#include <cassert>
#include <cstdio>
#include <limits>
#include <initializer_list>
int main() {
    using namespace uc_mw_classic;
    for (unsigned bits=0;bits<4096;++bits) {
        UcMwPad p;
        p.south=bits&1; p.east=bits&2; p.west=bits&4; p.north=bits&8;
        p.lb=bits&16; p.rb=bits&32; p.up=bits&64; p.down=bits&128;
        p.left=bits&256; p.right=bits&512; p.start=bits&1024; p.back=bits&2048;
        for (float lt : {0.0f,0.15f,0.16f,1.0f}) for (float rt : {0.0f,0.15f,0.16f,1.0f}) {
            p.lt=lt; p.rt=rt;
            const auto m=uc_mw_bindings(p,UcMwContext::menu);
            const auto d=uc_mw_bindings(p,UcMwContext::driving);
            const auto u=uc_mw_bindings(p,UcMwContext::unknown);
            const uint32_t common=(p.up?up:0u)|(p.down?down:0u)|(p.start?plus:0u)|(p.back?minus:0u);
            assert(m.buttons==(common|(p.south?a:0u)|(p.east?b:0u)|(p.west?y:0u)|(p.north?x:0u)|(p.lb?zl:0u)|(p.rb?zr:0u)|(p.left?left:0u)|(p.right?right:0u)));
            assert(m.lt==0 && m.rt==0 && !m.look_back_requested);
            assert(d.buttons==(common|(p.south?y:0u)|(p.east?x:0u)|(p.west?zr:0u)|(p.rb?left:0u)|(lt>0.15f?l:0u)|(rt>0.15f?r:0u)));
            assert(!(d.buttons&(a|b|zl|right)));
            assert(d.lt==lt && d.rt==rt && d.look_back_requested==(p.lb||p.north));
            assert(u.buttons==0 && u.lt==0 && u.rt==0 && !u.look_back_requested);
        }
    }
    UcMwPad p; p.lt=-1; p.rt=2;
    auto d=uc_mw_bindings(p,UcMwContext::driving);
    assert(d.lt==0 && d.rt==1 && d.buttons==r);
    p.lt=std::numeric_limits<float>::quiet_NaN(); p.rt=std::numeric_limits<float>::infinity();
    d=uc_mw_bindings(p,UcMwContext::driving);
    assert(d.lt==0 && d.rt==0 && d.buttons==0);
    std::puts("UC_MW_BINDINGS_TEST combinations=65536 contexts=3 passed=1");
}
