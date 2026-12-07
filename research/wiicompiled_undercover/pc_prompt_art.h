#pragma once
#include <cstddef>
#include <cstdint>

inline constexpr std::size_t uc_prompt_stride = 5460;
inline constexpr std::size_t uc_prompt_legacy_count = 5;
inline constexpr std::size_t uc_prompt_count = 9;
inline constexpr std::size_t uc_prompt_v2_size = uc_prompt_stride * 8;
inline constexpr std::size_t uc_prompt_legacy_size = uc_prompt_stride * uc_prompt_legacy_count;
inline constexpr std::size_t uc_prompt_size = uc_prompt_stride * uc_prompt_count;
inline constexpr uint64_t uc_prompt_hashes[uc_prompt_count] = {
    0xf07eda6cb91acfd4ULL, // Classic A: Enter
    0xe19f0b7db7912c4dULL, // Classic B: Backspace
    0xbf33733a4c917a1fULL, // Classic X: X (Alt alias)
    0x71a2059fff64f27aULL, // Classic Y: Space
    0xeea435121c970854ULL, // Plus: Escape (Tab alias)
    0x0a361cf79c1a5628ULL, // Map R: Up
    0xf773efb419f8ed22ULL, // Gray Plus: Tab (Escape alias; V3 artwork)
    0x5f662c333966ae35ULL, // Map L: Down
    0x39a282705a1b7ea0ULL  // Minus/Select: R
};
// Shared X/Y textures differ between the menu and MW driving maps.
// A/B replacements are menu-oriented; this is not action-aware rendering.
inline constexpr uint32_t uc_prompt_all_mask = (1u << uc_prompt_count)-1u;
inline constexpr uint32_t uc_prompt_pc_pad_mask = uc_prompt_all_mask & ~((1u<<2)|(1u<<3));
inline uint64_t uc_art_hash(const uint8_t* pixels, std::size_t size) {
    uint64_t hash = 0xcbf29ce484222325ULL;
    for (std::size_t i=0; i<size; ++i) {
        hash ^= pixels[i];
        hash *= 0x100000001b3ULL;
    }
    return hash;
}
inline const uint8_t* uc_prompt_select(const uint8_t* data, std::size_t size,
                                      int w, int h, uint64_t hash, uint32_t mask = uc_prompt_all_mask) {
    if (!data || (size != uc_prompt_size && size != uc_prompt_v2_size && size != uc_prompt_legacy_size) || w != 32 || h != 32) return nullptr;
    for (std::size_t i=0; i<size/uc_prompt_stride; ++i)
        if ((mask & (1u<<i)) && hash == uc_prompt_hashes[i]) return data + i * uc_prompt_stride;
    return nullptr;
}
