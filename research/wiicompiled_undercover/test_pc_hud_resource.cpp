#include "pc_hud_layout.h"
#include <cassert>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <string>
int main(int argc,char** argv) {
    assert(argc==2);
    std::ifstream f(argv[1],std::ios::binary);
    const std::vector<uint8_t> original((std::istreambuf_iterator<char>(f)),{});
    assert(original.size()==uc_hud_size);
    constexpr uint32_t name=0x80001000u,data=0x90001000u;
    std::string path="Global\\InGameHUD1P.bun";
    auto buffer=original;
    unsigned writes=0, reads=0;
    auto r8=[&](uint32_t a)->uint8_t {
        if(a>=name && a-name<=path.size()) return static_cast<uint8_t>(path.c_str()[a-name]);
        ++reads; return buffer.at(a-data);
    };
    auto w8=[&](uint32_t a,uint8_t v){++writes;buffer.at(a-data)=v;};
    auto run=[&](int margin,uint32_t addr=data,uint32_t size=uc_hud_size) {
        writes=reads=0;return uc_hud_resource(name,addr,size,margin,r8,w8);
    };
    for(int margin:{24,40}) {
        buffer=original;auto expected=original;assert(uc_hud_patch(expected,margin));
        assert(run(margin)==UcHudResult::applied && buffer==expected && writes==52 && reads==uc_hud_size);
        assert(run(margin)==UcHudResult::mismatch && writes==0 && buffer==expected);
    }
    buffer=original;assert(run(0)==UcHudResult::other && !writes && !reads);
    path="Global\\InGameHUD2P.bun";assert(run(40)==UcHudResult::other && !writes && !reads);
    path=std::string(260,'A');assert(run(40)==UcHudResult::other && !writes && !reads);
    path="Global\\InGameHUD1P.bun";
    assert(run(40,0x93fffff0u)==UcHudResult::mismatch && !writes && !reads);
    assert(run(40,data,uc_hud_size-1)==UcHudResult::mismatch && !writes && !reads);
    assert(uc_hud_resource(0xdeadbeefu,data,uc_hud_size,40,r8,w8)==UcHudResult::other && !writes && !reads);
    buffer[0]^=1;auto wrong=buffer;assert(run(40)==UcHudResult::mismatch && !writes && buffer==wrong);
    std::puts("UC_HUD_RESOURCE_TEST passed");
}
