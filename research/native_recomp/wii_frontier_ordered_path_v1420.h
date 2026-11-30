#pragma once
// Original-free, bounded ordered callback-label path witness helper.
// Store only relative indices into a privately authenticated sorted
// callback-label table. Never publish original PCs or real ordered paths.
// This helper is NOT wired into the live Wii callback or owner runner.
#include "wii_callback_frontier_v829.h"
#include <array>
#include <cstddef>
#include <cstdint>
#include <span>

namespace undercover::wii {

class BoundedOrderedFrontierPath {
public:
    static constexpr std::size_t Capacity = 64;
    bool observe(std::uint32_t pc, std::span<const CallbackFrontierWord> rows) noexcept {
        if (failed_ || rows.empty() || rows.size() > Capacity ||
            count_ >= Capacity) return fail();
        std::size_t at = rows.size();
        for (std::size_t i=0; i<rows.size(); ++i) {
            if (i && rows[i-1].pc>=rows[i].pc) return fail();
            if (rows[i].pc==pc) at=i;
        }
        if (at==rows.size()) return fail();
        ordinals_[count_++]=static_cast<std::uint8_t>(at);
        return true;
    }

    bool valid() const noexcept { return !failed_; }
    std::size_t visits() const noexcept { return count_; }

    // Only the owner-private output may print these indices or the digest.
    // The full sequence, not merely its hash, should be compared whenever
    // raw private owner reports from two runs are available.
    std::span<const std::uint8_t> ordinals() const noexcept {
        return {ordinals_.data(),count_};
    }
    bool same_path(const BoundedOrderedFrontierPath& other) const noexcept {
        if (failed_ || other.failed_ || count_!=other.count_) return false;
        for (std::size_t i=0; i<count_; ++i)
            if (ordinals_[i]!=other.ordinals_[i]) return false;
        return true;
    }
    std::uint64_t digest() const noexcept {
        // Deterministic FNV-1a, with cardinality and ordinals+1. This is
        // a diagnostic checksum, NOT a cryptographic proof of path identity.
        std::uint64_t state=UINT64_C(14695981039346656037);
        state=(state^static_cast<std::uint8_t>(count_))*UINT64_C(1099511628211);
        for (std::size_t i=0; i<count_; ++i)
            state=(state^static_cast<std::uint8_t>(ordinals_[i]+1u))*
                  UINT64_C(1099511628211);
        return state;
    }

private:
    bool fail() noexcept { failed_=true; return false; }
    std::array<std::uint8_t,Capacity> ordinals_{};
    std::size_t count_=0;
    bool failed_=false;
};
} // namespace undercover::wii
