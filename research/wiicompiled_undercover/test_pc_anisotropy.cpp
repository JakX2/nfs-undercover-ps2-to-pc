#include "pc_anisotropy.h"
#include <cassert>
#include <limits>
#include <vector>
using namespace uc_af;
int main() {
    assert(parse("original")==1 && parse("2")==2 && parse("4")==4 && parse("8")==8 && parse("16")==16);
    for(auto invalid:{"", "0", "1", "3", "32", "16x", " 8"}) {
        bool rejected=false; try { (void)parse(invalid); } catch(const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
    assert(limit(16,8)==8 && limit(4,16)==4 && limit(1,16)==1);
    assert(limit(16,0)==1 && limit(16,std::numeric_limits<float>::quiet_NaN())==1);
    assert(limit(16,std::numeric_limits<float>::infinity())==1);
    for(unsigned min=0;min<8;++min) for(unsigned mag=0;mag<2;++mag)
        assert(eligible(2,(min<<5)|(mag<<4),0,0)==(mag && (min==5 || min==6)));
    constexpr unsigned linear_mip=(6<<5)|16;
    assert(!eligible(0,linear_mip,0,0) && !eligible(1,linear_mip,0,0));
    assert(!eligible(5,linear_mip,1,0) && !eligible(5,linear_mip,0,1<<16));
    State s; std::vector<float> calls;
    auto set=[&](float v){calls.push_back(v);};
    s.update(0,true,set); assert(calls.empty());
    s.effective=8; s.update(0,true,set); s.update(0,true,set);
    s.update(1,true,set); s.update(0,false,set); s.update(0,false,set);
    s.update(8,true,set); s.update(0,true,set);
    assert((calls==std::vector<float>{8,8,1,8}));
}
