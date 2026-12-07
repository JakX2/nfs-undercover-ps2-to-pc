#pragma once
#include <algorithm>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <vector>
inline constexpr int uc_panel_width=1024,uc_panel_height=512,uc_panel_atlas=1024;
inline constexpr size_t uc_panel_bytes=size_t(uc_panel_width)*uc_panel_height*4;
inline std::atomic<bool> uc_pad_panel_uploaded{false};
inline bool uc_pad_panel_enabled() {
    static const bool enabled=[] {
        const char* v=std::getenv("UC_PC_PAD_PANEL");
        const char* d=std::getenv("UC_PC_CONTROL_DEVICE");
        const char* mw=std::getenv("UC_PC_MW_PRESET");
        return v && !std::strcmp(v,"1") && mw && !std::strcmp(mw,"1") && d && (!std::strcmp(d,"ps4") || !std::strcmp(d,"xbox"));
    }();
    return enabled;
}
struct UcPanelBox {int x0=256,y0=256,x1=0,y1=0;};
inline UcPanelBox uc_panel_bounds(const uint8_t* src) {
    UcPanelBox b;
    if(!src) return b;
    for(int y=0;y<256;++y) for(int x=0;x<256;++x) if(src[(y*256+x)*4+3]>=16) {
        b.x0=std::min(b.x0,x);b.y0=std::min(b.y0,y);
        b.x1=std::max(b.x1,x+1);b.y1=std::max(b.y1,y+1);
    }
    return b;
}
// Preserve the original atlas's occupied UV region. No guest geometry changes.
inline std::vector<uint8_t> uc_panel_fit(const uint8_t* panel,size_t n,UcPanelBox b) {
    if(!panel || n!=uc_panel_bytes || b.x0<0 || b.y0<0 || b.x1>256 || b.y1>256 || b.x1-b.x0<32 || b.y1-b.y0<32) return {};
    std::vector<uint8_t> result(size_t(uc_panel_atlas)*uc_panel_atlas*4);
    const int w=(b.x1-b.x0)*4,h=(b.y1-b.y0)*4;
    for(int y=0;y<h;++y) for(int x=0;x<w;++x) {
        const int px=x*uc_panel_width/w,py=y*uc_panel_height/h;
        std::memcpy(result.data()+(size_t(y+b.y0*4)*uc_panel_atlas+x+b.x0*4)*4,panel+(size_t(py)*uc_panel_width+px)*4,4);
    }
    return result;
}
inline std::vector<uint8_t> uc_panel_half(const std::vector<uint8_t>& src,int side) {
    if(side<2 || side>uc_panel_atlas || side%2 || src.size()!=size_t(side)*side*4) return {};
    const int dst=side/2;
    std::vector<uint8_t> out(size_t(dst)*dst*4);
    for(int y=0;y<dst;++y) for(int x=0;x<dst;++x) {
        unsigned alpha=0,rgb[3]={};
        for(int dy=0;dy<2;++dy) for(int dx=0;dx<2;++dx) {
            const auto* p=src.data()+(size_t(2*y+dy)*side+2*x+dx)*4;
            alpha+=p[3];for(int c=0;c<3;++c) rgb[c]+=unsigned(p[c])*p[3];
        }
        auto* p=out.data()+(size_t(y)*dst+x)*4;
        for(int c=0;c<3;++c) p[c]=alpha?uint8_t((rgb[c]+alpha/2)/alpha):0;
        p[3]=uint8_t((alpha+2)/4);
    }
    return out;
}
