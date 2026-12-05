#include "pc_debug_customize.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>

// Separate TU models the host UI and recomp target sharing a session flag.
void request_debug_customize(bool enabled);

int main() {
    assert(!uc_pc_debug_customize_requested.load());
    unsigned cases = 0;
    for (bool enabled : {false,true,false}) {
        request_debug_customize(enabled);
        assert(uc_pc_debug_customize_requested.load()==enabled);
        for (uint32_t sda : {0u,0x8070e8dfu,0x8070e8e0u,0x8070e8e1u,0xffffffffu}) {
            for (uint32_t original=0;original<256;++original) {
                assert(uc_pc_debug_customize_flag(sda,original)==
                    (enabled && sda==0x8070e8e0u ? 1u : original));
                ++cases;
            }
        }
    }
    std::printf("UC_DEBUG_CUSTOMIZE_TEST cases=%u passed=1\n",cases);
}
