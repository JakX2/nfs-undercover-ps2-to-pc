#include "pc_efb_slice.h"
#include <cassert>
#include <cstdio>
using namespace uc_efb;
int main() {
    std::vector<uint32_t> full(size_t(width)*height);
    for(size_t i=0;i<full.size();++i) full[i]=uint32_t(i);
    for(unsigned y=0;y<height;++y) for(unsigned x=0;x<width;++x) {
        const auto s=around_xy(x,y,1);
        assert(s.compact() && s.packed() && s.contains(x,y));
        assert(s.left+s.columns<=width && s.first+s.rows<=height);
        assert(s.bytes()<=packed_bytes && s.offset()==full_bytes);
        assert(s.index(s.left,s.first)==0);
        assert(s.index(s.left+s.columns-1,s.first+s.rows-1)==s.bytes()/8-1);
        assert(s.contains(x>7?x-7:0,y>7?y-7:0));
        assert(s.contains(std::min(width-1,x+7),std::min(height-1,y+7)));
        if(x>=8) assert(!s.contains(x-8,y));
        if(x+8<width) assert(!s.contains(x+8,y));
        if(y>=8) assert(!s.contains(x,y-8));
        if(y+8<height) assert(!s.contains(x,y+8));
        if((x%37==0 && y%29==0) || (x==639 && y==527)) {
            std::vector<uint32_t> region(s.bytes()/8);
            for(unsigned ry=s.first;ry<s.first+s.rows;++ry)
                for(unsigned rx=s.left;rx<s.left+s.columns;++rx) region[s.index(rx,ry)]=full[size_t(ry)*width+rx];
            assert(matches(s,region,full));region.back()^=1;assert(!matches(s,region,full));
        }
    }
    assert(!around_xy(width,0,1).compact());assert(!around_xy(0,height,1).compact());assert(!around_xy(0,0,0).compact());
    const auto row=around(123,1);assert(!row.packed() && row.bytes()==76800 && row.offset()==116*640*8);
    assert(around_xy(100,100,1).bytes()==1800);
    assert(!matches({527,2,1,0,15},{},full));
    assert(!matches({0,1,1,639,2},{},full));
    std::puts("UC_EFB_RECT_TEST coordinates=337920 passed=1");
}
