#pragma once
#include <atomic>
#include <cstdint>

// Render thread writes; translated game thread reads. Default is faithful.
inline std::atomic<bool> uc_pc_motion_blur{true};
inline uint32_t uc_pc_smear_mode(uint32_t original) noexcept {
    return uc_pc_motion_blur.load(std::memory_order_relaxed) ? original : 0u;
}
inline std::atomic<bool> uc_pc_speedbreaker_tint{true};
