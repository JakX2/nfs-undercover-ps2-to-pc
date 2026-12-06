#pragma once
#include "pc_anisotropy.h"
namespace uc_tf {
inline bool parse(std::string_view value) {
    if(value=="original") return false;
    if(value=="trilinear") return true;
    throw std::runtime_error("expected original or trilinear");
}
// Only upgrade existing linear mipmapped sampling from nearest mip selection
// to linear mip interpolation. Leave nearest, single-level and special draws alone.
inline bool upgrade(bool enabled,int levels,uint32_t mode0,uint32_t projection,uint32_t genmode) {
    return enabled && ((mode0>>5)&7u)==5u && uc_af::eligible(levels,mode0,projection,genmode);
}
} // namespace uc_tf
