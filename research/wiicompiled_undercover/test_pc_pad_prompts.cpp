#include "pc_prompt_art.h"
#include <array>
#include <cassert>
#include <cstdio>
int main() {
    std::array<uint8_t,uc_prompt_size> data{};
    static_assert(uc_prompt_size==49140);
    static_assert(uc_prompt_pc_pad_mask==0x1f3u);
    for (std::size_t n : {uc_prompt_legacy_size,uc_prompt_v2_size,uc_prompt_size}) {
        for (std::size_t i=0;i<uc_prompt_count;++i) {
            auto expected=i<n/uc_prompt_stride?data.data()+i*uc_prompt_stride:nullptr;
            assert(uc_prompt_select(data.data(),n,32,32,uc_prompt_hashes[i])==expected);
            assert(uc_prompt_select(data.data(),n,32,32,uc_prompt_hashes[i],uc_prompt_pc_pad_mask)==((i==2||i==3)?nullptr:expected));
            assert(!uc_prompt_select(data.data(),n,32,32,uc_prompt_hashes[i],0));
        }
    }
    assert(!uc_prompt_select(data.data(),data.size(),32,32,0,uc_prompt_pc_pad_mask));
    assert(!uc_prompt_select(data.data(),data.size(),64,16,uc_prompt_hashes[0],uc_prompt_pc_pad_mask));
    assert(!uc_prompt_select(data.data(),data.size()-1,32,32,uc_prompt_hashes[0],uc_prompt_pc_pad_mask));
    assert(!uc_prompt_select(nullptr,data.size(),32,32,uc_prompt_hashes[0],uc_prompt_pc_pad_mask));
    std::puts("UC_PAD_PROMPTS_TEST passed");
}
