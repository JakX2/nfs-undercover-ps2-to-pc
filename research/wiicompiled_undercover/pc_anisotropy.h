#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <string_view>
#include <stdexcept>

namespace uc_af {
inline int parse(std::string_view v) {
    if(v=="original") return 1;
    if(v=="2") return 2;
    if(v=="4") return 4;
    if(v=="8") return 8;
    if(v=="16") return 16;
    throw std::runtime_error("expected original, 2, 4, 8 or 16");
}
inline float limit(int requested,float maximum) {
    if(!std::isfinite(maximum) || maximum<1.0f || requested<=1) return 1.0f;
    return std::min(float(requested),maximum);
}
// Do not force mipmaps or change the game's min/mag filter, LOD or wrap.
inline bool eligible(int levels,uint32_t mode0,uint32_t projection,uint32_t genmode) {
    const unsigned min_filter=(mode0>>5)&7u;
    return levels>1 && projection==0 && ((genmode>>16)&7u)==0 &&
        (mode0&16u) && (min_filter==5 || min_filter==6);
}
struct State {
    float effective=1.0f;
    std::array<float,8> applied{1,1,1,1,1,1,1,1};
    template<class Set> void update(unsigned unit,bool allowed,Set set) {
        if(effective<=1.0f || unit>=applied.size()) return;
        const float next=allowed?effective:1.0f;
        if(applied[unit]==next) return;
        set(next);
        applied[unit]=next;
    }
};
} // namespace uc_af
