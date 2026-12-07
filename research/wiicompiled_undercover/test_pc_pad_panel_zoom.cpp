#include "pc_pad_panel_zoom.h"
#include <cassert>
#include <cstdio>
#include <limits>

static bool near(float a,float b) {return std::fabs(a-b)<0.002f;}
int main() {
    for (const char* s:{"","0","-1","2.3","1.9x","nan","inf","x"}) assert(uc_panel_zoom_factor(s)==1);
    assert(uc_panel_zoom_factor(nullptr)==1 && near(uc_panel_zoom_factor("1.9"),1.9f));
    UcPanelViewport v{20,30,1920,1440},out{};
    UcPanelPoint p[6]={{-0.4f,0.1f},{0, -0.5f},{0.4f,0.1f},{0,0.7f},{-0.4f,0.1f},{0.4f,0.1f}};
    assert(uc_panel_zoom_rect(v,p,4,1.9f,out));
    assert(near(out.w,3648) && near(out.h,2736));
    // Centre remains fixed horizontally and shifts up 3.6% vertically.
    assert(near(out.x+out.w*0.5f,v.x+v.w*0.5f));
    assert(near(out.y+out.h*0.55f,v.y+v.h*(0.55f-0.036f)));
    assert(uc_panel_zoom_rect(v,p,6,2,out));
    assert(!uc_panel_zoom_rect(v,p,3,2,out));
    assert(!uc_panel_zoom_rect(v,p,4,1,out));
    assert(!uc_panel_zoom_rect(v,p,4,3,out));
    assert(!uc_panel_zoom_rect({0,0,5000,1440},p,4,2,out));
    assert(!uc_panel_zoom_rect(v,nullptr,4,2,out));
    p[0].x=std::numeric_limits<float>::quiet_NaN();assert(!uc_panel_zoom_rect(v,p,4,2,out));
    p[0].x=-0.4f;
    for(auto& q:p) q.x+=1.0f;
    assert(!uc_panel_zoom_rect(v,p,4,2,out));
    for(auto& q:p) q={0,0};
    assert(!uc_panel_zoom_rect(v,p,4,2,out));
    std::puts("UC_PAD_PANEL_ZOOM_TEST passed");
}
