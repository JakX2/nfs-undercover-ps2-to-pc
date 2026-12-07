#pragma once
#include <chrono>
#include <cstddef>
#include <cstdint>

enum class UcWatchProbe { unavailable, dirty, clean };

// Shadow only: Exact runs exactly once, and its result is authoritative.
struct UcWatchShadow {
    uint64_t attempted=0,eligible=0,candidates=0,candidate_bytes=0;
    uint64_t pre_ns=0,exact_ns=0,post_ns=0;
    uint64_t mismatch=0,post_dirty=0,post_failed=0,stable=0,stable_bytes=0,stable_ns=0,stable_mismatch=0;
    template<class Probe,class Exact>
    bool compare(size_t size,Probe probe,Exact exact) {
        using Clock=std::chrono::steady_clock;
        auto elapsed=[](Clock::time_point t) {
            return uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t).count());
        };
        ++attempted;
        auto t=Clock::now();
        const auto before=probe();
        pre_ns+=elapsed(t);
        if(before==UcWatchProbe::unavailable) return exact();
        ++eligible;
        if(before!=UcWatchProbe::clean) return exact();
        ++candidates;candidate_bytes+=size;
        t=Clock::now();
        const bool same=exact();
        const auto ns=elapsed(t);
        exact_ns+=ns;
        if(!same) ++mismatch;
        t=Clock::now();
        const auto after=probe();
        post_ns+=elapsed(t);
        if(after==UcWatchProbe::unavailable) ++post_failed;
        else if(after==UcWatchProbe::dirty) ++post_dirty;
        else if(!same) ++stable_mismatch;
        else {++stable;stable_bytes+=size;stable_ns+=ns;}
        return same;
    }
};
