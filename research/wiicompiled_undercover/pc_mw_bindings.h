#pragma once
#include <cmath>
#include <cstdint>

// Standalone action-map model; not connected to the live input path until
// the original guest's menu/driving context and transition rules are verified.
enum class UcMwContext { unknown, menu, driving };
struct UcMwPad {
    bool south=false, east=false, west=false, north=false;
    bool lb=false, rb=false, up=false, down=false, left=false, right=false;
    bool start=false, back=false;
    float lt=0, rt=0;
};
struct UcMwResult {
    uint32_t buttons=0;
    float lt=0, rt=0;
    bool look_back_requested=false;
};
namespace uc_mw_classic {
constexpr uint32_t up=0x0001, left=0x0002, zr=0x0004, x=0x0008, a=0x0010,
    y=0x0020, b=0x0040, zl=0x0080, r=0x0200, plus=0x0400,
    minus=0x1000, l=0x2000, down=0x4000, right=0x8000;
}
inline float uc_mw_pedal(float v) {
    return std::isfinite(v) && v>0 ? (v<1 ? v : 1.0f) : 0.0f;
}
inline UcMwResult uc_mw_bindings(const UcMwPad& p, UcMwContext context) {
    using namespace uc_mw_classic;
    UcMwResult out;
    if (context==UcMwContext::unknown) return out;
    out.buttons=(p.up?up:0u)|(p.down?down:0u)|(p.start?plus:0u)|(p.back?minus:0u);
    if (context==UcMwContext::menu) {
        // Retain the existing PC face/shoulder menu mapping; no pedal bits.
        out.buttons|=(p.south?a:0u)|(p.east?b:0u)|(p.west?y:0u)|(p.north?x:0u)
            |(p.lb?zl:0u)|(p.rb?zr:0u)|(p.left?left:0u)|(p.right?right:0u);
        return out;
    }
    out.lt=uc_mw_pedal(p.lt); out.rt=uc_mw_pedal(p.rt);
    out.buttons|=(p.south?y:0u)|(p.east?x:0u)|(p.west?zr:0u)|(p.rb?left:0u)
        |(out.lt>0.15f?l:0u)|(out.rt>0.15f?r:0u);
    // Do not invent a Classic button for discrete look-back or map/SMS.
    out.look_back_requested=p.north||p.lb;
    return out;
}
