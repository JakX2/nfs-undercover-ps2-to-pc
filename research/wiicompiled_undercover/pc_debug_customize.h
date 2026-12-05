#pragma once
#include <atomic>
#include <cstdint>
#include <cstdio>

// Session-only host request. The SDL thread never writes guest memory.
inline std::atomic<bool> uc_pc_debug_customize_requested{false};

inline constexpr uint32_t uc_pc_debug_customize_sda = 0x8070e8e0u;

// RX9E69: preserve the original byte unless enabled at the verified SDA base.
// This is an override of one menu-construction read, not an immediate menu open.
inline uint32_t uc_pc_debug_customize_flag(uint32_t sda, uint32_t original) {
    if (sda != uc_pc_debug_customize_sda ||
            !uc_pc_debug_customize_requested.load(std::memory_order_relaxed)) return original;
    static std::atomic<bool> reported{false};
    if (!reported.exchange(true,std::memory_order_relaxed))
        std::fprintf(stderr,"UC_PC_DEBUG_CUSTOMIZE gate original=%u selected=1\n",unsigned(original));
    return 1u;
}
