#pragma once
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include "pc_mw_bindings.h"

// Guest publishes the observed context; host reads it under its pad mutex.
// A generation change also catches transitions between host input reads.
inline std::atomic<uint64_t> uc_mw_epoch{0};
inline bool uc_mw_pilot_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_MW_PRESET");
        const char* d=std::getenv("UC_PC_CONTROL_DEVICE");
        return s && !std::strcmp(s,"1") && d && (!std::strcmp(d,"xbox") || !std::strcmp(d,"ps4"));
    }();
    return enabled;
}
inline void uc_mw_publish(bool driving) {
    uint64_t old=uc_mw_epoch.load(std::memory_order_relaxed);
    while (bool(old&1u)!=driving && !uc_mw_epoch.compare_exchange_weak(old,((old&~uint64_t(1))+2)|uint64_t(driving),std::memory_order_release,std::memory_order_relaxed)) {}
}
// All reads remain on the guest polling path. Invalid addresses or a
// malformed frontend chain must never be treated as an empty frontend.
inline bool uc_mw_ram(uint32_t a,uint32_t n) {
    return !(a&3u) && ((a>=0x80000000u && a<0x81800000u && n<=0x81800000u-a) ||
                        (a>=0x90000000u && a<0x94000000u && n<=0x94000000u-a));
}
template<class R32>
inline bool uc_mw_driving(uint32_t sda,R32 read) {
    if (!uc_mw_ram(sda-0x2460u,4) || !uc_mw_ram(sda-0x2420u,4)) return false;
    const auto sim=read(sda-0x2460u);
    if (!uc_mw_ram(sim,0x2cu) || read(sim+0x28u)!=3 || read(sda-0x2420u)!=0) return false;
    const auto eng=read(0x8070ba10u);
    if (!uc_mw_ram(eng,4)) return false;
    const auto engine=read(eng);
    if (!uc_mw_ram(engine,228)) return false;
    auto node=read(engine+224u);
    for (unsigned i=0; node && i<128; ++i) {
        if (!uc_mw_ram(node,36) || read(node+32u)) return false;
        node=read(node+4u);
    }
    return node==0;
}
// The existing PC bridge stores physical positions in its normalized bits.
// Remap at read, not SDL sampling, so the latest guest context is used.
struct UcMwGate {
    uint64_t epoch=0;
    uint32_t blocked=0;
    bool ready=false;
    UcMwResult map(uint32_t raw,float lt,float rt,uint64_t current) {
        using namespace uc_mw_classic;
        constexpr uint32_t changing=a|b|x|y|zl|zr|left|right|l|r;
        const bool driving=(current&1u)!=0;
        lt=uc_mw_pedal(lt); rt=uc_mw_pedal(rt);
        uint32_t held=raw & ~(l|r);
        if (lt>0.01f) held|=l;
        if (rt>0.01f) held|=r;
        if (!ready || epoch!=current) {blocked=held&changing;epoch=current;ready=true;}
        blocked &= held;
        raw &= ~blocked;
        if (blocked&l) lt=0;
        if (blocked&r) rt=0;
        UcMwPad p;
        p.south=raw&a;p.east=raw&b;p.west=raw&y;p.north=raw&x;
        p.lb=raw&zl;p.rb=raw&zr;p.left=raw&left;p.right=raw&right;
        p.up=raw&up;p.down=raw&down;p.start=raw&plus;p.back=raw&minus;
        p.lt=lt;p.rt=rt;
        auto out=uc_mw_bindings(p,driving?UcMwContext::driving:UcMwContext::menu);
        // Preserve the old menu trigger shortcuts, including their analog values.
        if (!driving) {out.lt=lt;out.rt=rt;out.buttons|=(lt>0.15f?l:0u)|(rt>0.15f?r:0u);}
        out.buttons|=raw&0x0800u; // HOME remains subject to existing host setting.
        return out;
    }
};
