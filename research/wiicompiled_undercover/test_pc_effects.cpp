#include "pc_effects.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
int main() {
    assert(uc_pc_motion_blur.load());
    for (uint32_t mode : {0u,1u,2u,3u,0xffffffffu}) {
        uc_pc_motion_blur.store(true);
        assert(uc_pc_smear_mode(mode)==mode);
        uc_pc_motion_blur.store(false);
        assert(uc_pc_smear_mode(mode)==0u);
    }
    uc_pc_motion_blur.store(true);
    assert(uc_pc_smear_mode(2)==2);
    std::puts("UC_EFFECTS_TEST passed");
}
