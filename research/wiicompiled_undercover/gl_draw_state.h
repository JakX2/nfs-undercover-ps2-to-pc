#pragma once
#include <array>
#include <cstddef>
#include <cstdint>

// Draw-local state memoization. All non-draw mutations invalidate the
// affected slots before another draw; no assumptions about GL defaults.
template<size_t N> struct UcDrawSlot {
    std::array<uint32_t,N> key{};
    bool valid = false;
    uint64_t checks = 0, skips = 0;
    void invalidate() { valid = false; }
    bool needs(std::array<uint32_t,N> next, bool enabled, bool profile) {
        if (profile) ++checks;
        if (!enabled) return true;
        if (valid && key == next) {
            if (profile) ++skips;
            return false;
        }
        key = next;
        valid = true;
        return true;
    }
};
struct UcDrawState {
    UcDrawSlot<1> framebuffer, program, depth;
    UcDrawSlot<6> viewport;
    UcDrawSlot<4> scissor;
    UcDrawSlot<2> color, cull;
    UcDrawSlot<1> texture[8], sampler[8];
    void invalidate_textures() {
        for (auto& s : texture) s.invalidate();
    }
    void invalidate() {
        framebuffer.invalidate(); program.invalidate(); depth.invalidate();
        viewport.invalidate(); scissor.invalidate(); color.invalidate(); cull.invalidate();
        invalidate_textures();
        for (auto& s : sampler) s.invalidate();
    }
};
