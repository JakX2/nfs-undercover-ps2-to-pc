#pragma once
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// RX9E69 licensed playlist initialization only. Never edit profile entries.
namespace uc_eatrax_unified {
constexpr uint32_t base = 0x8062AA78u;
constexpr unsigned tracks = 30;
using States = std::array<uint8_t,tracks>;
struct Masks { uint32_t first=0, second=0, common=0; bool valid=true; };
inline Masks classify(const States& states) {
    Masks m;
    for(unsigned i=0;i<tracks;++i) {
        const uint32_t bit=1u<<i;
        switch(states[i]) {
        case 0: break;
        case 1: m.first|=bit; m.common|=bit; break;
        case 2: m.second|=bit; m.common|=bit; break;
        case 3: m.common|=bit; break; // Original UI writes 3 when enabling a track.
        case 4: m.first|=bit; m.second|=bit; m.common|=bit; break;
        default: m.valid=false; return m;
        }
    }
    return m;
}
inline uint32_t count(uint32_t bits) {
    uint32_t n=0;
    while(bits) { bits&=bits-1; ++n; }
    return n;
}
enum class Result { gated, invalid, mismatch, unchanged, applied };
struct Decision { Result result; uint32_t mask; };
inline Decision decide(uint32_t mode,const States& states,uint32_t a,uint32_t b,
                       uint32_t count_a,uint32_t count_b) {
    if(mode==0) return {Result::gated,0};
    const auto m=classify(states);
    if(!m.valid) return {Result::invalid,0};
    if(a!=m.first || b!=m.second || count_a!=count(a) || count_b!=count(b))
        return {Result::mismatch,0};
    if(a==m.common && b==m.common) return {Result::unchanged,m.common};
    return {Result::applied,m.common};
}
inline bool enabled() {
    static const bool on=[] { const char* v=std::getenv("UC_PC_EATRAX_UNIFIED");
        return v && std::strcmp(v,"1")==0; }();
    return on;
}
inline void report(Decision d,uint32_t a,uint32_t b) {
    static std::atomic<unsigned> reports{0};
    unsigned n=reports.load(std::memory_order_relaxed);
    do { if(n>=32) return; }
    while(!reports.compare_exchange_weak(n,n+1,std::memory_order_relaxed));
    const char* status="invalid";
    switch(d.result) {
    case Result::gated: status="gated"; break;
    case Result::invalid: break;
    case Result::mismatch: status="mismatch"; break;
    case Result::unchanged: status="unchanged"; break;
    case Result::applied: status="applied"; break;
    }
    std::fprintf(stderr,"UC_EATRAX_UNIFIED status=%s original=%08X/%08X common=%08X\n",
                 status,unsigned(a),unsigned(b),unsigned(d.mask));
}
// Caller supplies the validated 30-entry snapshot indexed by track ID.
// This runs immediately before the original code copies the masks to the
// working shuffle pools. Preserve original reset, cursor and playback logic.
template<class R32,class W32>
inline Decision apply(uint32_t table,uint32_t mode,const States& states,
                      uint32_t a,uint32_t b,R32 read32,W32 write32) {
    if(table!=base) return {Result::invalid,0};
    if(mode==0) return {Result::gated,0};
    if(read32(base)!=a || read32(base+0x18u)!=b) return {Result::mismatch,0};
    const auto d=decide(mode,states,a,b,read32(base+8u),read32(base+0x20u));
    if(d.result==Result::applied) {
        write32(base,d.mask);
        write32(base+0x18u,d.mask);
        write32(base+8u,count(d.mask));
        write32(base+0x20u,count(d.mask));
    }
    return d;
}
} // namespace uc_eatrax_unified
