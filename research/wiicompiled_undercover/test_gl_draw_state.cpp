#include "gl_draw_state.h"
#include <cassert>
#include <cstdio>
#include <random>

// Model state changes by a renderer outside the draw path. Compare the
// effective state from cached writes against unconditional reference writes.
template<size_t N> void exercise(UcDrawSlot<N>& slot, std::mt19937& rng) {
    std::array<uint32_t,N> want{}, actual{}, reference{};
    for (unsigned i=0;i<100000;++i) {
        switch (rng()%5) {
        case 0: want[rng()%N] = rng(); break;
        case 1: actual[rng()%N] = rng(); slot.invalidate(); break;
        default: break;
        }
        reference = want;
        if (slot.needs(want,true,true)) actual=want;
        assert(actual==reference);
    }
    assert(slot.checks==100000 && slot.skips>0 && slot.skips<slot.checks);
}
int main() {
    UcDrawState cache;
    std::mt19937 rng(12345);
    exercise(cache.framebuffer,rng); exercise(cache.program,rng);
    exercise(cache.depth,rng); exercise(cache.viewport,rng);
    exercise(cache.scissor,rng); exercise(cache.color,rng); exercise(cache.cull,rng);
    for (int i=0;i<8;++i) {
        exercise(cache.texture[i],rng); exercise(cache.sampler[i],rng);
    }
    cache.invalidate_textures();
    for (int i=0;i<8;++i) {
        assert(!cache.texture[i].valid);
        assert(cache.sampler[i].valid);
        // A newly allocated texture may reuse the deleted object's GL name.
        auto reused = cache.texture[i].key;
        assert(cache.texture[i].needs(reused,true,true));
        assert(!cache.texture[i].needs(reused,true,true));
    }
    cache.invalidate();
    assert(!cache.framebuffer.valid && !cache.program.valid && !cache.depth.valid);
    assert(!cache.viewport.valid && !cache.scissor.valid && !cache.color.valid && !cache.cull.valid);
    for (int i=0;i<8;++i) assert(!cache.texture[i].valid && !cache.sampler[i].valid);
    UcDrawSlot<1> disabled;
    for (int i=0;i<100;++i) assert(disabled.needs({42},false,true));
    assert(disabled.checks==100 && disabled.skips==0 && !disabled.valid);
    std::puts("UC_GL_STATE_TEST 2300000 randomized slot transitions and invalidation passed");
}
