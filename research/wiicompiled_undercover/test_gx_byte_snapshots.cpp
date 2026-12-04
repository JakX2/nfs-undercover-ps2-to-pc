#include "gx_byte_snapshots.h"
#include <cassert>
#include <chrono>
#include <cstdio>
#include <random>
#include <vector>

using Match = UcByteSnapshots::Match;
// Original pinned WiiKit hash, used here to compare the cost of the same
// unchanged-buffer test. The production fallback remains unmodified.
static uint64_t original_hash(const uint8_t* p, size_t n) {
    uint64_t h = 0x9E3779B97F4A7C15ull ^ n;
    size_t i = 0;
    for (; i + 8 <= n; i += 8) {
        uint64_t w;
        std::memcpy(&w, p+i, 8);
        h = (h ^ w) * 0xFF51AFD7ED558CCDull;
        h ^= h >> 29;
    }
    for (; i < n; ++i) h = (h ^ p[i]) * 0x100000001B3ull;
    return h;
}
int main() {
    UcByteSnapshots cache(4096);
    std::vector<uint8_t> data(1024, 17);
    assert(cache.compare(1, data.data(), data.size()) == Match::missing);
    assert(cache.save(1, data.data(), data.size()));
    assert(cache.resident() == 1024);
    assert(cache.compare(1, data.data(), data.size()) == Match::same);
    data.back() ^= 1;
    assert(cache.compare(1, data.data(), data.size()) == Match::different);
    assert(cache.compare(1, data.data(), data.size()-1) == Match::different);
    assert(cache.save(1, data.data(), data.size()));
    assert(cache.resident() == 1024);
    assert(cache.compare(1, data.data(), data.size()) == Match::same);
    std::vector<uint8_t> large(4096, 42);
    assert(!cache.save(2, large.data(), large.size()));
    assert(cache.compare(1, data.data(), data.size()) == Match::same);
    assert(cache.save(1, large.data(), large.size()));
    assert(cache.resident() == 4096);
    assert(cache.compare(1, large.data(), large.size()) == Match::same);
    large.push_back(8);
    assert(!cache.save(1, large.data(), large.size()));
    assert(cache.resident() == 0);
    assert(cache.compare(1, large.data(), large.size()) == Match::missing);
    assert(!cache.save(1, large.data(), 0));
    std::mt19937 rng(12345);
    UcByteSnapshots exact(8192);
    std::unordered_map<uint32_t, std::vector<uint8_t>> reference;
    size_t resident = 0;
    for (unsigned i = 0; i < 10000; ++i) {
        uint32_t key = rng() % 32;
        std::vector<uint8_t> bytes(1 + rng() % 2048);
        for (auto& b : bytes) b = uint8_t(rng());
        auto it = reference.find(key);
        if (it != reference.end() && rng()%2) bytes = it->second;
        auto want = it == reference.end() ? Match::missing : it->second == bytes ? Match::same : Match::different;
        assert(exact.compare(key, bytes.data(), bytes.size()) == want);
        if (it != reference.end()) { resident -= it->second.size(); reference.erase(it); }
        bool fits = bytes.size() <= 8192-resident;
        assert(exact.save(key, bytes.data(), bytes.size()) == fits);
        if (fits) { resident += bytes.size(); reference[key] = bytes; }
        assert(exact.resident() == resident);
    }
    // Repeated unchanged 128 KiB regions, rotating over 32 independent
    // buffers. This is a microbenchmark, not a game frame-time estimate.
    constexpr size_t n = 128*1024;
    constexpr unsigned regions = 32, loops = 40000;
    UcByteSnapshots bench(n*regions);
    std::vector<uint8_t> source(n*regions);
    uint64_t hashes[regions];
    for (auto& b : source) b = uint8_t(rng());
    for (unsigned i = 0; i < regions; ++i) {
        assert(bench.save(i, source.data()+i*n, n));
        hashes[i] = original_hash(source.data()+i*n, n);
    }
    using clock = std::chrono::steady_clock;
    auto t = clock::now();
    unsigned hits = 0;
    for (unsigned i = 0; i < loops; ++i) {
        unsigned k = i % regions;
        hits += original_hash(source.data()+k*n,n) == hashes[k];
    }
    auto mid = clock::now();
    for (unsigned i = 0; i < loops; ++i) {
        unsigned k = i % regions;
        hits += bench.compare(k, source.data()+k*n,n) == Match::same;
    }
    auto end = clock::now();
    assert(hits == 2*loops);
    std::printf("UC_GX_SNAPSHOT_TEST cases=10000 bytes_per_method=%zu hash_ms=%.3f compare_ms=%.3f passed=1\n", n*loops,
        std::chrono::duration<double,std::milli>(mid-t).count(),
        std::chrono::duration<double,std::milli>(end-mid).count());
}
