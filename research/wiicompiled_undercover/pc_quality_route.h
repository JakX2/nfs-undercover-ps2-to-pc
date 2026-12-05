#pragma once
#include <cstdint>

namespace uc_car_lod {
enum class Mode { original, trace, player_a, traffic_b, traffic_a, traffic_a_all, ai_b_pilot, ai_b_known, ai_a_pilot, police_b_pilot, traffic_a_extra, ai_b_expanded, quality_combined };
// Combine only individually observed higher-detail selections. Preserve
// each research mode's original range, render and fallback policy.
inline constexpr Mode quality_route(Mode m,uint32_t type,uint32_t usage) {
    if (m!=Mode::quality_combined) return m;
    if (usage==4) {
        switch (type) {
            case 47: case 48: case 50: case 51: case 62: case 63: return Mode::traffic_a_all;
            case 49: case 60: return Mode::traffic_a_extra;
            default: break;
        }
    } else if (usage==2) {
        switch (type) {
            case 4: case 9: case 18: case 22: case 26: case 30: return Mode::ai_b_known;
            case 3: return Mode::ai_b_expanded;
            default: break;
        }
    } else if (usage==3 && type==72) return Mode::police_b_pilot;
    return Mode::original;
}
} // namespace uc_car_lod
