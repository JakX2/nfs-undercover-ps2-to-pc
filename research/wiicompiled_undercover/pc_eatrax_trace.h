#pragma once
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Read-only startup-opt-in diagnostics. No guest state changes.
inline bool uc_eatrax_trace_enabled() {
    static const bool enabled=[] {
        const char* v=std::getenv("UC_PC_EATRAX_TRACE");
        return v && std::strcmp(v,"1")==0;
    }();
    return enabled;
}
struct UcEATraxTraceLimit {
    std::atomic<unsigned> count{0};
    bool accept() {
        unsigned n=count.load(std::memory_order_relaxed);
        while(n<128) {
            if(count.compare_exchange_weak(n,n+1,std::memory_order_relaxed)) return true;
        }
        return false;
    }
};
enum class UcEATraxTrace { Init, Class, Licensed, Chyron };
template<UcEATraxTrace Kind>
inline void uc_eatrax_trace(uint32_t a,uint32_t b,uint32_t c,uint32_t d) {
    if(!uc_eatrax_trace_enabled()) return;
    static UcEATraxTraceLimit limit;
    if(!limit.accept()) return;
    const char* format=nullptr;
    if constexpr(Kind==UcEATraxTrace::Init) format="UC_EATRAX_INIT reset=%u mask0=%08X mask1=%08X filter_arg=%u\n";
    else if constexpr(Kind==UcEATraxTrace::Class) format="UC_EATRAX_CLASS value=%u parameter=%08X handle=%08X offset=%u\n";
    else if constexpr(Kind==UcEATraxTrace::Licensed) format="UC_EATRAX_LICENSED requested=%08X selected=%08X project_slot=%u selector_bank=%u\n";
    else if constexpr(Kind==UcEATraxTrace::Chyron) format="UC_EATRAX_CHYRON record_key=%08X list_index=%u selector_bank=%u event=%08X\n";
    std::fprintf(stderr,format,(unsigned)a,(unsigned)b,(unsigned)c,(unsigned)d);
}
