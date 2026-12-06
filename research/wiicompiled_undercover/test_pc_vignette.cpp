#include "pc_vignette.h"
#include <initializer_list>
#include <cassert>
int main() {
    constexpr uint32_t p=0x81000000u;
    uint32_t hash=uc_vignette::hash,flags=0xa0000400u;
    unsigned reads=0,writes=0;
    auto read=[&](uint32_t a){++reads;assert(a==p+16u || a==p+28u);return a==p+16u?hash:flags;};
    auto write=[&](uint32_t a,uint32_t v){assert(a==p+28u);++writes;flags=v;};
    assert(!uc_vignette::hide(false,p,read,write));
    for(uint32_t a:{0u,p+1u,0x817fffe4u,0x93ffffe4u,0xffffffffu})assert(!uc_vignette::hide(true,a,read,write));
    assert(reads==0 && writes==0);
    hash=0;assert(!uc_vignette::hide(true,p,read,write));assert(writes==0);
    hash=uc_vignette::hash;assert(uc_vignette::hide(true,p,read,write));
    assert(flags==0xa2400401u && writes==1);
    assert(uc_vignette::hide(true,p,read,write));assert(flags==0xa2400401u && writes==2);
    std::puts("UC_VIGNETTE_TEST passed");
}
