#include "pc_prompt_art.h"
#include <array>
#include <cassert>
#include <cstdio>
int main() {
    std::array<uint8_t,uc_prompt_size> data{};
    static_assert(uc_prompt_size==49140);
    static_assert(uc_prompt_v2_size==43680);
    std::array<uint8_t,uc_prompt_v2_size> intermediate{};
    static_assert(uc_prompt_legacy_size==27300);
    std::array<uint8_t,uc_prompt_legacy_size> legacy{};
    for (std::size_t i=0;i<uc_prompt_count;++i) {
        const auto* p=uc_prompt_select(data.data(),data.size(),32,32,uc_prompt_hashes[i]);
        assert(p==data.data()+i*uc_prompt_stride);
        assert(p+uc_prompt_stride<=data.data()+data.size());
        const auto* old=uc_prompt_select(legacy.data(),legacy.size(),32,32,uc_prompt_hashes[i]);
        if(i<uc_prompt_legacy_count) assert(old==legacy.data()+i*uc_prompt_stride);
        else assert(old==nullptr);
        const auto* mid=uc_prompt_select(intermediate.data(),intermediate.size(),32,32,uc_prompt_hashes[i]);
        if(i<8) assert(mid==intermediate.data()+i*uc_prompt_stride);
        else assert(mid==nullptr);
        for (std::size_t j=i+1;j<uc_prompt_count;++j) assert(uc_prompt_hashes[i]!=uc_prompt_hashes[j]);
    }
    assert(!uc_prompt_select(data.data(),data.size(),32,32,0x44a41c8aeb2d1363ULL));
    assert(!uc_prompt_select(data.data(),data.size()-1,32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(data.data(),data.size()+1,32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(nullptr,data.size(),32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(data.data(),data.size(),64,16,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(data.data(),6*uc_prompt_stride,32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(legacy.data(),legacy.size()-1,32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(legacy.data(),legacy.size()+1,32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(intermediate.data(),intermediate.size()-1,32,32,uc_prompt_hashes[0]));
    assert(!uc_prompt_select(intermediate.data(),intermediate.size()+1,32,32,uc_prompt_hashes[0]));
    constexpr uint8_t hello[]={'h','e','l','l','o'};
    assert(uc_art_hash(hello,5)==0xa430d84680aabd0bULL);
    std::puts("UC_PROMPT_ART_TEST passed");
}
