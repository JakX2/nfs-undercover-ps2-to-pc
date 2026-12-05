#pragma once
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

// Shared platform artwork selection, with an explicit research override. Exact linear
// RGBA8 content identity, independent of GX texture IDs and disc packing.
inline constexpr size_t uc_hero_bytes = 512u * 512u * 4u;
inline constexpr uint64_t uc_hero_original = 0xe43bdc28271ddfa8ULL;
inline constexpr uint64_t uc_hero_black = 0x5e64d122ad81ca8dULL;
inline constexpr uint64_t uc_hero_inverse = 0x59cd8ca4b6ff108dULL;
inline uint64_t uc_hero_hash(const uint8_t* p, size_t n) {
    uint64_t hash = 0xcbf29ce484222325ULL;
    for (size_t i=0; i<n; ++i) { hash ^= p[i]; hash *= 0x100000001b3ULL; }
    return hash;
}
inline std::vector<uint8_t> uc_hero_load(const char* path, bool inverse_only = false) {
    if (!path || !*path) return {};
    std::vector<uint8_t> bytes(uc_hero_bytes);
    FILE* f = std::fopen(path,"rb");
    if (!f) { std::fprintf(stderr,"UC_HERO_PROBE cannot open override; original retained\n"); return {}; }
    const size_t n = std::fread(bytes.data(),1,bytes.size(),f);
    const int extra = std::fgetc(f);
    const bool ok = n == bytes.size() && extra == EOF && !std::ferror(f);
    std::fclose(f);
    const uint64_t hash = ok ? uc_hero_hash(bytes.data(),bytes.size()) : 0;
    if (!ok || (hash != uc_hero_inverse && (inverse_only || hash != uc_hero_black))) {
        std::fprintf(stderr,"UC_HERO_PROBE invalid override; original retained\n");
        return {};
    }
    std::fprintf(stderr,"UC_HERO_PROBE variant=%s\n",hash == uc_hero_inverse ? "inverse" : "black");
    return bytes;
}
inline const uint8_t* uc_hero_probe_select(const uint8_t* pixels, size_t available,
                                           int w, int h, int levels, bool ps2 = false) {
    // Called only on the renderer thread. Environment is startup-only.
    static const char* const probe = std::getenv("UC_PC_HERO_PROBE");
    const bool research = probe && *probe;
    if (!research && !ps2) return nullptr;
    const char* path = research ? probe : "porsche_hero_inverse_probe.rgba";
    if (!path || !*path || w != 512 || h != 512 || !pixels || available < uc_hero_bytes)
        return nullptr;
    if (uc_hero_hash(pixels,uc_hero_bytes) != uc_hero_original) return nullptr;
    if (levels != 1) {
        static bool warned = false;
        if (!warned) { warned = true; std::fprintf(stderr,"UC_HERO_PROBE matched source but levels=%d; original retained\n",levels); }
        return nullptr;
    }
    static const auto replacement = uc_hero_load(path, !research);
    return replacement.empty() ? nullptr : replacement.data();
}
