#pragma once
#include <array>
#include <cstdint>

// Validated playlist reader shared by the optional unified policy and archived tests.
inline bool uc_eatrax_ram(uint32_t addr,uint32_t bytes) {
    return (addr>=0x80000000u && addr<0x81800000u && bytes<=0x81800000u-addr) ||
           (addr>=0x90000000u && addr<0x94000000u && bytes<=0x94000000u-addr);
}
struct UcEATraxPlaylist {
    std::array<uint32_t,30> keys{};
    std::array<uint8_t,30> states{};
    bool operator==(const UcEATraxPlaylist& other) const {
        return keys==other.keys && states==other.states;
    }
};
template<class R32,class R8>
inline bool uc_eatrax_read_playlist(uint32_t profile,uint32_t count,R32 read32,R8 read8,UcEATraxPlaylist& out) {
    if(count!=30 || (profile&3u) || !uc_eatrax_ram(profile,0x40)) return false;
    if(read32(profile+0x3cu)!=count) return false;
    const uint32_t list=read32(profile+0x34u);
    if((list&3u) || !uc_eatrax_ram(list,count*12u)) return false;
    UcEATraxPlaylist next{};
    uint32_t seen=0;
    for(uint32_t i=0;i<count;++i) {
        const uint32_t entry=list+12u*i,id=read32(entry),key=read32(entry+4u);
        const uint8_t state=read8(entry+8u);
        if(id>=30 || (seen&(1u<<id)) || key==0 || state>4) return false;
        seen|=1u<<id;
        next.keys[id]=key; next.states[id]=state;
    }
    if(seen!=0x3fffffffu) return false;
    out=next;
    return true;
}
