#include "pc_song_overlay.h"
#include <cassert>
#include <array>
#include <string>
int main() {
    constexpr uint32_t obj=0x81000000u,out=0x81001000u;
    unsigned writes=0, reads=0, contexts=0;
    uint32_t type=2,guid=0x0010434fu,hash=0xa6d27c83u,lang=0xdaeb4cddu;
    bool menu=true;
    std::array<uint16_t,1024> buffer{};
    auto r32=[&](uint32_t a) {
        ++reads;
        switch(a-obj){case 12:return guid;case 16:return hash;case 24:return type;case 100:return lang;default:assert(false);return 0u;}
    };
    auto r16=[&](uint32_t a){++reads;return buffer.at((a-out)/2);};
    auto context=[&]{++contexts;return menu;};
    auto w16=[&](uint32_t a,uint16_t v){assert(a==out&&v==0);++writes;buffer[0]=v;};
    auto run=[&]{return uc_song_overlay_apply(obj,out,r32,r16,context,w16);};
    unsigned cases=0;
    for(unsigned flags=0;flags<32;++flags) for(const std::string text:{"MISSING STRING","MISSING STRING!","Song: valid","","SAVING..."}) {
        type=(flags&1)?1u:2u;
        guid=(flags&2)?0x000f635bu:0x0010434fu;
        hash=(flags&4)?0x545570c6u:0xa6d27c83u;
        lang=(flags&8)?0x018d53cdu:0xdaeb4cddu;
        menu=!(flags&16);
        buffer.fill(0);
        for(size_t i=0;i<text.size();++i)buffer.at(i)=static_cast<unsigned char>(text[i]);
        const auto before=buffer;
        const auto prev=writes;
        const bool expected=flags==0 && text=="MISSING STRING";
        assert(run()==expected && writes==prev+unsigned(expected));
        auto after=before;if(expected)after[0]=0;
        assert(buffer==after);++cases;
    }
    auto before=reads;
    for(auto a:{0u,obj+1,0x817fffdcu,0xffffffffu})assert(!uc_song_overlay_apply(a,out,r32,r16,context,w16));
    for(auto a:{0u,out+1,0x817ffffeu,0xffffffffu})assert(!uc_song_overlay_apply(obj,a,r32,r16,context,w16));
    assert(reads==before && writes==1 && contexts==2);
    std::printf("UC_SONG_OVERLAY_TEST %u combinations + 8 invalid ranges passed\n",cases);
}
