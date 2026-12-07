#include "pc_pad_layout_trace.h"
#include <cassert>
#include <map>
int main() {
    constexpr uint32_t obj=0x80001000u,slot=0x80002000u,engine=0x80003000u,node=0x80004000u,name=0x80005000u;
    std::map<uint32_t,uint32_t> m{{0x8070ba10u,slot},{slot,engine},{engine+224u,node},{node+32u,1},{node+12u,name},{node+4u,0},{obj+12u,7},{obj+16u,8},{obj+24u,2},{obj+100u,9}};
    auto r32=[&](uint32_t a){return m.at(a);};
    constexpr char pkg[]="FeControllerConfig_Rev.fng";
    auto r8=[&](uint32_t a){assert(a>=name && a<name+sizeof(pkg));return uint8_t(pkg[a-name]);};
    UcPadLayoutTrace t; unsigned reports=0;
    auto report=[&](const UcPadLayoutKey& k,bool full){assert(k.hash==8);assert(full==(t.count==512));++reports;};
    t.observe(obj,r32,r8,report);t.observe(obj,r32,r8,report);
    assert(reports==1 && t.seen[0].language==9);
    m[node+32u]=0;m[obj+12u]=10;t.observe(obj,r32,r8,report);assert(reports==1);
    m[node+32u]=1;m[obj+24u]=1;t.observe(obj,r32,r8,report);assert(reports==2 && t.seen[1].language==0);
    t.observe(0,r32,r8,report);t.observe(obj+1,r32,r8,report);assert(reports==2);
    for(unsigned i=0;i<600;++i){m[obj+12u]=100+i;t.observe(obj,r32,r8,report);}
    assert(reports==512);
}
