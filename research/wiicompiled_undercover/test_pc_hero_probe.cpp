#include "pc_hero_probe.h"
#include <cassert>
#include <fstream>
#include <iterator>
#include <string>

int main(int argc, char** argv) {
    assert(argc==3);
    std::ifstream f(argv[1],std::ios::binary);
    std::vector<uint8_t> src((std::istreambuf_iterator<char>(f)),{});
    assert(src.size()==uc_hero_bytes && uc_hero_hash(src.data(),src.size())==uc_hero_original);
    const std::string mode=argv[2];
    const bool ps2=mode=="persistent" || mode=="fallback";
    const bool enabled=mode=="match" || mode=="inverse" || mode=="persistent";
    const uint64_t expected=(mode=="inverse" || mode=="persistent") ? uc_hero_inverse : uc_hero_black;
    for (int w : {0,256,512,1024}) for (int h : {0,256,512,1024})
        for (int l : {0,1,2,10}) for (size_t n : {size_t(0),uc_hero_bytes-1,uc_hero_bytes}) {
            auto* p=uc_hero_probe_select(src.data(),n,w,h,l,ps2);
            assert(bool(p)==(enabled && w==512 && h==512 && l==1 && n==uc_hero_bytes));
            if(p) assert(uc_hero_hash(p,uc_hero_bytes)==expected);
        }
    src[0]^=1;
    assert(!uc_hero_probe_select(src.data(),src.size(),512,512,1,ps2));
    assert(!uc_hero_probe_select(nullptr,uc_hero_bytes,512,512,1,ps2));
    std::puts("UC_HERO_PROBE_TEST 192 cases and modified/null source passed");
}
