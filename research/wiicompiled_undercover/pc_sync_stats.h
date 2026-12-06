#pragma once
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <mutex>

namespace uc_sync {
using Clock = std::chrono::steady_clock;
inline uint64_t elapsed(Clock::time_point start, Clock::time_point end=Clock::now()) {
    return uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(end-start).count());
}
struct Duration {
    uint64_t count=0, ns=0, max_ns=0;
    void add(uint64_t n) { ++count; ns+=n; max_ns=std::max(max_ns,n); }
    double ms() const { return double(ns)/1e6; }
    double max_ms() const { return double(max_ns)/1e6; }
    Duration take() { auto result=*this; *this={}; return result; }
};
// Producer completion and render-thread reporting may cross an interval.
// Keep each count/sum/max tuple coherent, not necessarily paired by request.
struct SharedDuration {
    std::mutex mx;
    Duration value;
    void add(uint64_t n) { std::lock_guard<std::mutex> l(mx); value.add(n); }
    Duration take() { std::lock_guard<std::mutex> l(mx); return value.take(); }
};
struct Selection {
    uint64_t attempts=0, fallback=0, missing=0, older=0, coalesced=0;
    void record(bool found,bool used_fallback,uint64_t generation,uint64_t latest) {
        ++attempts;
        if(!found) ++missing;
        if(used_fallback) ++fallback;
        if(found && generation && generation<latest) ++older;
    }
    void retrace(uint32_t previous,uint32_t current) {
        const uint32_t delta=current-previous;
        if(delta>1) coalesced+=delta-1;
    }
    Selection take() { auto result=*this; *this={}; return result; }
};
struct PeekStats {
    struct Totals {
        uint64_t snapshots=0, depth=0, color=0, invalid=0, depth_only=0, small=0;
        uint64_t max_peeks=0, max_area=0;
    } totals;
    bool active=false;
    unsigned x0=640,y0=528,x1=0,y1=0;
    uint64_t depth=0,color=0,invalid=0;
    // Finalize the previous snapshot only when its successor is ready.
    void begin() {
        if(active) {
            ++totals.snapshots; totals.depth+=depth; totals.color+=color; totals.invalid+=invalid;
            const uint64_t n=depth+color;
            const uint64_t area=n?uint64_t(x1-x0+1)*(y1-y0+1):0;
            if(depth && !color && !invalid) ++totals.depth_only;
            if(n && !invalid && x1-x0<8 && y1-y0<8) ++totals.small;
            totals.max_peeks=std::max(totals.max_peeks,n);
            totals.max_area=std::max(totals.max_area,area);
        }
        active=true; x0=640;y0=528;x1=y1=0;depth=color=invalid=0;
    }
    void sample(unsigned x,unsigned y,bool z) {
        if(!active) return;
        if(x>=640 || y>=528) { ++invalid; return; }
        if(z) ++depth; else ++color;
        x0=std::min(x0,x);y0=std::min(y0,y);x1=std::max(x1,x);y1=std::max(y1,y);
    }
    Totals take() { auto result=totals; totals={}; return result; }
};
} // namespace uc_sync
