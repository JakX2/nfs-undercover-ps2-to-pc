#pragma once
#include <cstdint>
#include <cstddef>
#include <cstring>
#include <array>

// Pure renderer state only. Unknown registers and commands with side effects
// are intentionally excluded, including the two-bank TEV colour writes.
inline bool uc_pure_bp(uint32_t r) {
    return r == 0x00 || (r >= 0x06 && r <= 0x0e) ||
        r == 0x20 || r == 0x21 || (r >= 0x25 && r <= 0x43) ||
        (r >= 0x49 && r <= 0x51) || r == 0x59 ||
        (r >= 0x80 && r <= 0x9b) || (r >= 0xa0 && r <= 0xbb) ||
        (r >= 0xc0 && r <= 0xdf) || (r >= 0xe8 && r <= 0xf4);
}
struct UcGxRecordState {
    std::array<uint32_t,256> bp{};
    std::array<bool,256> bp_seen{};
    std::array<uint32_t,0x1058> xf{};
    std::array<bool,0x1058> xf_seen{};
    bool bp_needed(uint32_t reg, uint32_t val) {
        if (!uc_pure_bp(reg)) return true;
        bool needed = !bp_seen[reg] || bp[reg] != val;
        bp_seen[reg] = true; bp[reg] = val;
        return needed;
    }
    bool xf_needed(uint32_t addr, uint32_t n, const uint32_t* words) {
        bool needed = false;
        for (uint32_t i=0; i<n; ++i) {
            needed |= !xf_seen[addr+i] || xf[addr+i] != words[i];
            xf_seen[addr+i] = true; xf[addr+i] = words[i];
        }
        return needed;
    }
};
// Called only for a complete burst into a verified contiguous RAM range.
// Return false for any unusual pointer configuration; caller keeps the
// original byte-wise path, including wrapping in the middle of a burst.
inline bool uc_fifo_contiguous(uint32_t ptr, uint32_t end, int n) {
    constexpr uint32_t mask = 0x1fffffffu;
    uint32_t at = ptr & mask, stop = end & mask;
    if (n != 32 || (at & 31)) return false;
    if (!(at < 0x01800000u || (at >= 0x10000000u && at < 0x14000000u))) return false;
    return !end || stop <= at || stop >= at+32;
}
inline uint32_t uc_fifo_advance(uint32_t ptr,uint32_t base,uint32_t end) {
    constexpr uint32_t mask = 0x1fffffffu, wrap=0x20000000u;
    uint32_t next=(ptr&mask)+32;
    return end && next==(end&mask) ? (base&mask)|wrap : (ptr&wrap)|next;
}
