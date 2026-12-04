#pragma once
#include "video.h"
#include <array>
#include <functional>
#include <string_view>

// Same byte sequence as pinned WiiKit gx_shader_key, with no allocation.
struct UcShaderKey {
    std::array<uint32_t, 2 * GX_SHADER_REGS_MAX> words;
    int count;
    UcShaderKey(const uint32_t* bp, const uint32_t* xf, uint8_t flags) {
        GxShaderReg regs[GX_SHADER_REGS_MAX];
        count = gx_shader_regs(bp, xf, flags, regs);
        for (int i = 0; i < count; ++i) {
            words[2*i] = (uint32_t(regs[i].space) << 16) | regs[i].addr;
            words[2*i+1] = regs[i].value;
        }
    }
    std::string_view view() const {
        return {reinterpret_cast<const char*>(words.data()), size_t(count) * 8};
    }
};
struct UcShaderKeyHash {
    using is_transparent = void;
    size_t operator()(std::string_view key) const noexcept {
        return std::hash<std::string_view>{}(key);
    }
};
