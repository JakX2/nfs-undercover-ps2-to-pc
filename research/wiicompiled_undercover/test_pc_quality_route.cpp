#include "pc_quality_route.h"
#include <cassert>
#include <cstdio>
#include <limits>
using namespace uc_car_lod;
int main() {
    unsigned accepted=0,cases=0;
    for (uint32_t t=0;t<100;++t) for (uint32_t u=0;u<8;++u) {
        const bool old_traffic=u==4&&(t==47||t==48||t==50||t==51||t==62||t==63);
        const bool extra_traffic=u==4&&(t==49||t==60);
        const bool old_ai=u==2&&(t==4||t==9||t==18||t==22||t==26||t==30);
        const bool extra_ai=u==2&&t==3;
        const bool police=u==3&&t==72;
        const Mode expected=old_traffic?Mode::traffic_a_all:extra_traffic?Mode::traffic_a_extra:
            old_ai?Mode::ai_b_known:extra_ai?Mode::ai_b_expanded:police?Mode::police_b_pilot:Mode::original;
        assert(quality_route(Mode::quality_combined,t,u)==expected);
        accepted+=expected!=Mode::original;
        ++cases;
        for (unsigned i=0;i<static_cast<unsigned>(Mode::quality_combined);++i) {
            const auto m=static_cast<Mode>(i);
            assert(quality_route(m,t,u)==m);
            ++cases;
        }
    }
    assert(accepted==16);
    assert(quality_route(Mode::quality_combined,0xffffffffu,4)==Mode::original);
    assert(quality_route(Mode::quality_combined,48,0xffffffffu)==Mode::original);
    std::printf("UC_QUALITY_ROUTE_TEST cases=%u eligible=%u + 2 sentinel tests passed\n",cases,accepted);
}
