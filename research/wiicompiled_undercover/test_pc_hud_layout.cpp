#include "pc_hud_layout.h"
#include <cassert>
#include <fstream>
#include <iterator>
#include <cstdio>
int main(int argc,char** argv) {
    assert(argc==2);
    std::ifstream f(argv[1],std::ios::binary);
    const std::vector<uint8_t> original((std::istreambuf_iterator<char>(f)),{});
    assert(original.size()==uc_hud_size);
    assert(uc_hud_path("C:/UC-private/disc/files/GLOBAL/INGAMEHUD1P.BUN"));
    assert(uc_hud_path("C:\\disc\\files\\GLOBAL\\INGAMEHUD1P.BUN"));
    assert(!uc_hud_path("C:/disc/files/GLOBAL/INGAMEHUD2P.BUN"));
    assert(!uc_hud_path("C:/disc/files/GLOBAL/INGAMEHUD1P.BUN.bak"));
    for(int margin:{24,64}) {
        auto patched=original;
        assert(uc_hud_patch(patched,margin));
        std::vector<bool> changed(patched.size(),false);
        for(auto field:uc_hud_fields) {
            assert(uc_hud_le32(patched.data()+field.offset)==uc_hud_float_bits(field.original+field.direction*margin));
            assert(uc_hud_le32(patched.data()+field.offset+4)==uc_hud_float_bits(field.original_y+(margin==64?24:0)));
            for(unsigned i=0;i<(margin==64?8u:4u);++i) changed[field.offset+i]=true;
        }
        for(std::size_t i=0;i<patched.size();++i) if(!changed[i]) assert(patched[i]==original[i]);
        std::vector<uint8_t> copy(patched.size());
        for(std::size_t i=0;i<copy.size();i+=511) {
            auto n=std::min<std::size_t>(511,copy.size()-i);
            assert(uc_hud_copy(patched,i,copy.data()+i,n));
        }
        assert(copy==patched);
        assert(!uc_hud_copy(patched,patched.size()-1,copy.data(),2));
        assert(!uc_hud_copy(patched,UINT64_MAX,copy.data(),1));
        assert(!uc_hud_copy(patched,0,nullptr,1));
        assert(!uc_hud_patch(patched,margin));
    }
    for(int margin:{0,1,40,65}) {auto b=original;assert(!uc_hud_patch(b,margin)&&b==original);}
    auto b=original;b[0]^=1;auto wrong=b;assert(!uc_hud_patch(b,24)&&b==wrong);
    b=original;b.pop_back();wrong=b;assert(!uc_hud_patch(b,24)&&b==wrong);
    std::puts("UC_HUD_LAYOUT_TEST passed");
}
