#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace uc_vignette {
constexpr uint32_t hash = 0x93AB61D1u;
inline bool off() {
    static const bool value=[] { const char* s=std::getenv("UC_PC_VIGNETTE");
        return s && std::strcmp(s,"off")==0; }();
    return value;
}
inline bool valid(uint32_t p) {
    return !(p&3u) && ((p>=0x80000000u && p<=0x81800000u-32u) ||
                        (p>=0x90000000u && p<=0x94000000u-32u));
}
template<class R,class W>
inline bool hide(bool disabled,uint32_t p,R read,W write) {
    if(!disabled || !valid(p) || read(p+16u)!=hash) return false;
    // Equivalent to original FE::Object::SetVisibility(object,false).
    write(p+28u,read(p+28u)|0x02400001u);
    return true;
}
}
