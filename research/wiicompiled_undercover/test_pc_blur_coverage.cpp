#include "pc_blur_coverage.h"
#include <cassert>
#include <cstdio>
#include <limits>
#include <unordered_map>
using namespace uc_blur_coverage;
int main() {
    assert(parse_mode(nullptr)==Mode::extend);
    assert(parse_mode("extend")==Mode::extend);
    assert(parse_mode("trace")==Mode::original);
    assert(parse_mode("original")==Mode::original);
    assert(parse_mode("")==Mode::original);
    assert(parse_mode("invalid")==Mode::original);
    assert(mode()==parse_mode(std::getenv("UC_PC_BLUR_COVERAGE")));
    Rect out{};
    const Rect t{0,0,640,480};
    assert(expand({8,9,632,471},t,out));
    assert(out.l==0 && out.t==0 && out.r==640 && out.b==480);
    assert(expand({-8,9,632,490},t,out));
    assert(out.l==-8 && out.t==0 && out.r==640 && out.b==490);
    assert(!expand(t,t,out));
    assert(!expand({0,0,320,480},t,out));
    assert(!expand({100,0,640,480},t,out));
    assert(!expand({0,0,std::numeric_limits<float>::infinity(),480},t,out));
    assert(!expand({0,0,std::numeric_limits<float>::quiet_NaN(),480},t,out));
    constexpr uint32_t view=0x81000000,poly=0x81001000,target=0x81002000;
    std::unordered_map<uint32_t,uint32_t> mem{{view+8,1},{view+80,target},{target+12,0},{target+16,0},
        {target+20,640},{target+24,480},{0x8070b6dcu,target},{0x8070b7b8u,0}};
    const std::array<float,8> xy{8,9,632,9,632,471,8,471};
    for(unsigned i=0;i<4;++i) for(unsigned j=0;j<2;++j) mem[poly+16*i+4*j]=bits(xy[2*i+j]);
    for(unsigned i=0;i<4;++i) {mem[poly+16*i+8]=0x12345678;mem[poly+64+8*i]=0x87654321;mem[poly+128+4*i]=0x13572468;}
    const auto original=mem;
    unsigned reads=0,writes=0;
    auto read=[&](uint32_t a){assert(a!=0x8070b7b0u);++reads;return mem.at(a);};
    auto write=[&](uint32_t a,uint32_t v){assert(a>=poly && a<poly+64 && (a-poly)%16<8);++writes;mem.at(a)=v;};
    auto run=[&](Mode m=Mode::extend,uint32_t v=view,uint32_t p=poly,uint32_t fx=103,uint32_t sub=0){return before(m,v,p,fx,sub,read,write);};
    assert(!run(Mode::original).poly && reads==0);
    assert(!run(Mode::extend,view+1).poly && reads==0);
    assert(!run(Mode::extend,view,poly,102).poly && reads==0);
    assert(!run(parse_mode("trace")).poly && reads==0 && writes==0 && mem==original);
    assert(!run(Mode::extend,view,poly,103,1).poly && writes==0);
    mem[view+8]=2;assert(!run().poly);mem=original;
    mem[0x8070b6dcu]=0;assert(!run().poly);mem=original;
    mem[0x8070b7b8u]=1;assert(!run().poly);mem=original;
    mem[poly+16]=bits(633);assert(!run().poly);mem=original;
    assert(writes==0);
    auto saved=run();assert(saved.poly==poly && writes==8);
    for(unsigned i=0;i<4;++i) {assert(mem[poly+16*i+8]==original.at(poly+16*i+8));assert(mem[poly+64+8*i]==original.at(poly+64+8*i));assert(mem[poly+128+4*i]==original.at(poly+128+4*i));}
    assert(as_float(mem[poly])==0 && as_float(mem[poly+32])==640 && as_float(mem[poly+36])==480);
    saved.restore(write);assert(writes==16 && mem==original);
    std::puts("UC_BLUR_COVERAGE_TEST passed");
}
