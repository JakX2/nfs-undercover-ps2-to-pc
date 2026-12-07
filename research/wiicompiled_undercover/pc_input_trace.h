#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Diagnostic only. No guest memory accesses, writes or inferred context.
inline bool uc_input_trace_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_INPUT_TRACE");
        return s && std::strcmp(s,"1")==0;
    }();
    return enabled;
}
struct UcInputTraceCounter {
    std::atomic<uint64_t> calls{0};
    std::atomic<uint64_t> last_ms{0};
    bool observe(uint64_t ms) {
        calls.fetch_add(1,std::memory_order_relaxed);
        // Store time+1 so time zero is distinguishable from never reported.
        uint64_t stamp=ms+1, previous=last_ms.load(std::memory_order_relaxed);
        if (previous && (stamp<=previous || stamp-previous<1000)) return false;
        return last_ms.compare_exchange_strong(previous,stamp,std::memory_order_relaxed);
    }
};
template<uint32_t Address>
inline void uc_input_trace(uint32_t lr) {
    if (!uc_input_trace_enabled()) return;
    static UcInputTraceCounter counter;
    const auto now=std::chrono::steady_clock::now().time_since_epoch();
    const auto ms=static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::milliseconds>(now).count());
    if (counter.observe(ms))
        std::fprintf(stderr,"UC_INPUT_TRACE ms=%llu fn=%08X lr=%08X calls=%llu\n",
            static_cast<unsigned long long>(ms),static_cast<unsigned>(Address),static_cast<unsigned>(lr),
            static_cast<unsigned long long>(counter.calls.load(std::memory_order_relaxed)));
}
