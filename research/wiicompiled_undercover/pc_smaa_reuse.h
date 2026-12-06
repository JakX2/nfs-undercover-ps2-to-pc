#pragma once
#include <cstdint>

namespace uc_smaa {
// Every XFB copy gets a unique render-thread generation, even without profiling.
// A texture name alone is not an identity: the same texture is overwritten.
struct FrameKey {
    uint64_t generation=0;
    unsigned source=0;
    int sw=0,sh=0,w=0,h=0;
    bool valid() const { return generation && source && sw>0 && sh>0 && w>0 && h>0; }
    bool operator==(const FrameKey& b) const {
        return generation==b.generation && source==b.source && sw==b.sw && sh==b.sh && w==b.w && h==b.h;
    }
};
struct Reuse {
    struct Interval { uint64_t full=0,reused=0; };
    FrameKey key{};
    Interval interval{};
    bool hit(bool enabled,const FrameKey& current) const {
        return enabled && current.valid() && key==current;
    }
    void invalidate() { key={}; }
    void record(bool enabled,const FrameKey& current,bool reused) {
        if(reused) ++interval.reused; else ++interval.full;
        key=enabled && current.valid()?current:FrameKey{};
    }
    Interval take() { const auto result=interval;interval={};return result; }
};
} // namespace uc_smaa
