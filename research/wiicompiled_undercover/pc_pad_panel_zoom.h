#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdlib>

struct UcPanelViewport { float x=0,y=0,w=0,h=0; };
struct UcPanelPoint { float x=0,y=0; };
inline float uc_panel_zoom_factor(const char* s) {
    if (!s || !*s) return 1.0f;
    char* end=nullptr;
    const float z=std::strtof(s,&end);
    return end!=s && !*end && std::isfinite(z) && z>=1.0f && z<=2.2f ? z : 1.0f;
}
// Clip coordinates are already viewport-sign corrected, as in the GX shader.
// Zoom about the projected quad centre and move upward in top-row-first EFB.
inline bool uc_panel_zoom_rect(UcPanelViewport v,const UcPanelPoint* points,
                               std::size_t n,float scale,UcPanelViewport& out) {
    if (!points || (n!=4 && n!=6) || !std::isfinite(scale) || scale<=1 || scale>2.2f ||
        !std::isfinite(v.x) || !std::isfinite(v.y) || !std::isfinite(v.w) || !std::isfinite(v.h) ||
        v.w<=0 || v.h<=0 || v.w*scale>8192 || v.h*scale>8192) return false;
    float x0=points[0].x,x1=x0,y0=points[0].y,y1=y0;
    for (std::size_t i=0;i<n;++i) {
        const auto p=points[i];
        if (!std::isfinite(p.x) || !std::isfinite(p.y)) return false;
        x0=std::min(x0,p.x);x1=std::max(x1,p.x);
        y0=std::min(y0,p.y);y1=std::max(y1,p.y);
    }
    if (x1-x0<0.05f || y1-y0<0.05f || x1-x0>2.5f || y1-y0>2.5f) return false;
    const float cx=(x0+x1)*0.25f+0.5f,cy=(y0+y1)*0.25f+0.5f;
    if (cx<0.25f || cx>0.75f || cy<0.25f || cy>0.8f) return false;
    out={v.x+v.w*(1-scale)*cx,v.y+v.h*((1-scale)*cy-0.04f*(scale-1)),v.w*scale,v.h*scale};
    return true;
}
