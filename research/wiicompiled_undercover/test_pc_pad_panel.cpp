#include "pc_pad_panel.h"
#include <cassert>
#include <cstdio>
int main() {
    std::vector<uint8_t> src(256*256*4);
    assert(uc_panel_bounds(src.data()).x1==0);
    for(int y=30;y<130;++y) for(int x=4;x<244;++x) src[(y*256+x)*4+3]=255;
    auto b=uc_panel_bounds(src.data());assert(b.x0==4 && b.x1==244 && b.y0==30 && b.y1==130);
    std::vector<uint8_t> panel(uc_panel_bytes,255);
    auto atlas=uc_panel_fit(panel.data(),panel.size(),b);assert(atlas.size()==1024*1024*4);
    assert(atlas[(120*1024+16)*4+3]==255 && atlas[(119*1024+16)*4+3]==0);
    assert(atlas[(519*1024+975)*4+3]==255 && atlas[(520*1024+975)*4+3]==0);
    assert(uc_panel_fit(panel.data(),panel.size()-1,b).empty());assert(uc_panel_fit(panel.data(),panel.size(),{-1,0,256,256}).empty());
    for(int side=1024;side>1;side/=2){atlas=uc_panel_half(atlas,side);assert(atlas.size()==size_t(side/2)*(side/2)*4);}
    std::vector<uint8_t> edge{255,0,0,255,0,255,0,0,0,255,0,0,0,255,0,0};
    auto mip=uc_panel_half(edge,2);assert(mip[0]==255 && mip[1]==0 && mip[3]==64);
    std::puts("UC_PAD_PANEL_TEST passed");
}
