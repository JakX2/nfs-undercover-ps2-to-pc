#include "pc_eatrax_trace.h"
#include <cassert>
#include <algorithm>
int main() {
    constexpr uint32_t profile=0x81000000u,list=0x81001000u;
    std::array<uint32_t,30> ids{},keys{};
    std::array<uint8_t,30> states{};
    for(unsigned i=0;i<30;++i) {ids[i]=29-i;keys[i]=0xEA982069u+ids[i];states[i]=ids[i]%5;}
    uint32_t ptr=list,size=30;
    unsigned reads=0;
    auto r32=[&](uint32_t a) {
        ++reads;
        if(a==profile+0x34u)return ptr;
        if(a==profile+0x3cu)return size;
        assert(a>=list && a<list+360);
        const unsigned off=a-list;
        assert(off%12==0 || off%12==4);
        return off%12==0?ids.at(off/12):keys.at(off/12);
    };
    auto r8=[&](uint32_t a) {assert(a>=list && a<list+360 && (a-list)%12==8);return states.at((a-list)/12);};
    UcEATraxPlaylist p;
    auto run=[&]{return uc_eatrax_read_playlist(profile,30,r32,r8,p);};
    assert(run());
    for(unsigned i=0;i<30;++i)assert(p.keys[i]==0xEA982069u+i && p.states[i]==i%5);
    const auto original=p;
    auto bad=[&]{assert(!run() && p==original);};
    ids[0]=30;bad();ids[0]=28;bad();ids[0]=29;
    keys[0]=0;bad();keys[0]=0xEA982069u+29;
    states[0]=5;bad();states[0]=4;assert(run());states[0]=original.states[29];assert(run());
    ptr=list+1;bad();ptr=0x817fff00u;bad();ptr=list;
    size=29;bad();size=30;
    const auto before=reads;
    for(uint32_t n:{0u,29u,31u,0xffffffffu})assert(!uc_eatrax_read_playlist(profile,n,r32,r8,p));
    for(uint32_t a:{0u,profile+1u,0x817ffffcu,0xffffffffu})assert(!uc_eatrax_read_playlist(a,30,r32,r8,p));
    assert(reads==before && run());
    UcEATraxPlaylistTrace trace;unsigned reports=0;
    for(unsigned i=0;i<100;++i)trace.observe(p,[&](const auto&){++reports;});
    assert(reports==1);
    for(unsigned i=0;i<32;++i){p.states[0]^=1;trace.observe(p,[&](const auto&){++reports;});}
    assert(reports==16);
    std::puts("UC_EATRAX_PLAYLIST_TEST valid reversed IDs, invalid input and change-only cap passed");
}
