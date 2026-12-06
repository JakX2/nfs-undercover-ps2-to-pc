#include "pc_efb_slice.h"
#include <cassert>
using namespace uc_efb;
int main() {
    Slice full; assert(!full.compact() && full.bytes()==2703360 && full.index(639,527)==337919);
    assert(depth_hint(0xC8400000u|(527u<<12)|(639u<<2)));
    assert(!depth_hint(0xC8000000u) && !depth_hint(0xC8400000u|(528u<<12)) && !depth_hint(0xC8400000u|(640u<<2)));
    for(unsigned y=0;y<height;++y) {
        auto s=around(y,42);assert(s.compact() && s.rows<=15 && s.first+s.rows<=height);
        for(unsigned z=0;z<height;++z) assert(s.contains(z)==(z+7>=y && z<=y+7));
        assert(s.index(0,s.first)==0 && s.index(width-1,s.first+s.rows-1)==s.rows*width-1);
    }
    assert(!around(528,1).compact() && !around(0,0).compact());
    auto s=around(123,1); assert(s.rows==15 && s.bytes()==76800 && s.offset()==116*640*8);
    std::vector<uint32_t> words(size_t(width)*height*2),c,z,sc,sz;
    for(size_t i=0;i<words.size()/2;++i){words[2*i]=uint32_t(i);float f=float(i%1024)/1023;std::memcpy(&words[2*i+1],&f,4);}
    decode(words,c,z);
    auto begin=words.begin()+s.offset()/4;
    decode(std::vector<uint32_t>(begin,begin+s.bytes()/4),sc,sz);
    assert(matches(s,sc,c)&&matches(s,sz,z));
    assert(z[0]==0&&z[1023]==16777215);
    sz[0]^=1;assert(!matches(s,sz,z));
    assert(!matches(s,{},z));
    assert(!matches({527,2,1},sc,z));
}
