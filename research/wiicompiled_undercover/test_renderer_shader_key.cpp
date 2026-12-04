#include "renderer_shader_key.h"
#include <chrono>
#include <cstdio>
#include <random>
#include <string>
#include <unordered_map>

std::string gx_shader_key(const uint32_t*, const uint32_t*, uint8_t);
int main() {
    uint32_t bp[256]{}, xf[0x1058]{};
    std::mt19937 rng(12345);
    std::unordered_map<std::string, unsigned, UcShaderKeyHash, std::equal_to<>> map;
    for (unsigned i = 0; i < 10000; ++i) {
        for (auto& v : bp) v = rng() & 0xffffff;
        for (auto& v : xf) v = rng();
        uint8_t flags = uint8_t(rng());
        UcShaderKey k(bp, xf, flags);
        auto old = gx_shader_key(bp, xf, flags);
        if (k.view() != old || k.count <= 0 || k.count > GX_SHADER_REGS_MAX) return 1;
        map.emplace(old, i);
        auto found = map.find(k.view());
        if (found == map.end() || found->second != i) return 2;
    }
    // Same state, same hash lookup: this tests the common cache-hit path only.
    bp[0] = 0x3c00; xf[0x1009] = 2; xf[0x103f] = 8;
    auto old = gx_shader_key(bp, xf, 2);
    map.emplace(old, 42);
    unsigned long long sum = 0;
    using clock = std::chrono::steady_clock;
    auto t = clock::now();
    for (unsigned i = 0; i < 1000000; ++i) sum += map.find(gx_shader_key(bp, xf, 2))->second;
    auto mid = clock::now();
    for (unsigned i = 0; i < 1000000; ++i) {
        UcShaderKey k(bp, xf, 2); sum += map.find(k.view())->second;
    }
    auto end = clock::now();
    if (sum != 84000000) return 3;
    std::printf("UC_SHADER_KEY_TEST states=10000 lookups=2000000 old_ms=%.3f new_ms=%.3f passed=1\n",
        std::chrono::duration<double, std::milli>(mid-t).count(),
        std::chrono::duration<double, std::milli>(end-mid).count());
}
