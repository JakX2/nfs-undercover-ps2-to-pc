#include "pc_mw_live.h"
#include <cassert>
#include <map>
int main() {
    using namespace uc_mw_classic;
    std::map<uint32_t,uint32_t> m{{0x80700000u-0x2460u,0x90000000u},{0x90000028u,3},{0x80700000u-0x2420u,0},{0x8070ba10u,0x80001000u},{0x80001000u,0x80002000u},{0x800020e0u,0}};
    auto read=[&](uint32_t a){assert(uc_mw_ram(a,4));return m.at(a);};
    assert(uc_mw_driving(0x80700000u,read));
    for(uint32_t state:{0u,1u,2u,4u,5u}) {m[0x90000028u]=state;assert(!uc_mw_driving(0x80700000u,read));}
    m[0x90000028u]=3;m[0x80700000u-0x2420u]=1;assert(!uc_mw_driving(0x80700000u,read));m[0x80700000u-0x2420u]=0;
    m[0x800020e0u]=0x80003000u;m[0x80003020u]=1;assert(!uc_mw_driving(0x80700000u,read));
    m[0x80003020u]=0;m[0x80003004u]=0x80003000u;assert(!uc_mw_driving(0x80700000u,read));
    m[0x80003004u]=0;assert(uc_mw_driving(0x80700000u,read));
    m[0x800020e0u]=0xfffffffcu;assert(!uc_mw_driving(0x80700000u,read));
    assert(!uc_mw_driving(0,read));
    uc_mw_publish(true);assert(uc_mw_epoch.load()==3);uc_mw_publish(true);assert(uc_mw_epoch.load()==3);uc_mw_publish(false);assert(uc_mw_epoch.load()==4);
    UcMwGate gate;gate.map(0,0,0,0);
    assert(gate.map(a|b|plus,0,0,0).buttons==(a|b|plus));
    assert(gate.map(a|b|plus,0,1,3).buttons==plus);
    assert(gate.map(a|b,0,1,3).rt==0);
    gate.map(0,0,0,3);
    assert(gate.map(a|b|y|zr|up|minus,0.5f,1,3).buttons==(y|x|zr|left|up|minus|l|r));
    assert(gate.map(a,0,0,4).buttons==0);
    gate.map(0,0,0,4);assert(gate.map(a,0,0,4).buttons==a);
    // All button masks preserve the existing menu mapping, after release.
    for(unsigned bits=0;bits<65536;++bits){UcMwGate g;g.map(0,0,0,0);auto o=g.map(bits,0,0,0);assert(o.buttons==(bits&(a|b|x|y|zl|zr|up|down|left|right|plus|minus|0x0800u)));}
}
