#pragma once
#include <atomic>
#include <array>
#include <mutex>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "pc_eatrax_playlist.h"

// Archived standalone research helpers; no normal runtime hook calls these.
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
enum class UcEATraxTrace { Init, Class, Licensed, Chyron, Selector };
template<UcEATraxTrace Kind>
inline void uc_eatrax_trace(uint32_t a,uint32_t b,uint32_t c,uint32_t d) {
    if(!uc_eatrax_trace_enabled()) return;
    if constexpr(Kind==UcEATraxTrace::Chyron) {
        thread_local std::array<uint32_t,4> previous{};
        thread_local bool seen=false;
        const std::array<uint32_t,4> next{a,b,c,d};
        if(seen && next==previous) return;
        previous=next; seen=true;
    }
    static UcEATraxTraceLimit limit;
    if(!limit.accept()) return;
    const char* format=nullptr;
    if constexpr(Kind==UcEATraxTrace::Init) format="UC_EATRAX_INIT reset=%u mask0=%08X mask1=%08X filter_arg=%u\n";
    else if constexpr(Kind==UcEATraxTrace::Class) format="UC_EATRAX_CLASS value=%u parameter=%08X handle=%08X offset=%u\n";
    else if constexpr(Kind==UcEATraxTrace::Licensed) format="UC_EATRAX_LICENSED requested=%08X selected=%08X project_slot=%u selector_bank=%u\n";
    else if constexpr(Kind==UcEATraxTrace::Chyron) format="UC_EATRAX_CHYRON record_key=%08X list_index=%u selector_bank=%u event=%08X\n";
    else if constexpr(Kind==UcEATraxTrace::Selector) format="UC_EATRAX_SELECTOR bank=%u id=%u remaining=%08X record_key=%08X\n";
    std::fprintf(stderr,format,(unsigned)a,(unsigned)b,(unsigned)c,(unsigned)d);
}

struct UcEATraxPlaylistTrace {
    std::mutex mutex;
    UcEATraxPlaylist previous{};
    unsigned reports=0;
    template<class Report>
    void observe(const UcEATraxPlaylist& next,Report report) {
        std::lock_guard<std::mutex> lock(mutex);
        if(reports>=16 || (reports && next==previous)) return;
        previous=next;
        ++reports;
        report(next);
    }
};
template<class R32,class R8>
inline void uc_eatrax_playlist(uint32_t profile,uint32_t count,uint32_t caller,uint32_t mode,R32 read32,R8 read8) {
    if(!uc_eatrax_trace_enabled()) return;
    static UcEATraxPlaylistTrace trace;
    UcEATraxPlaylist snapshot;
    if(!uc_eatrax_read_playlist(profile,count,read32,read8,snapshot)) return;
    trace.observe(snapshot,[&](const UcEATraxPlaylist& p) {
        char line[640];
        int n=std::snprintf(line,sizeof(line),"UC_EATRAX_PLAYLIST caller=%08X dal_result=%u entries=",(unsigned)caller,(unsigned)mode);
        if(n<0 || static_cast<size_t>(n)>=sizeof(line)) return;
        for(unsigned i=0;i<30;++i) {
            const int k=std::snprintf(line+n,sizeof(line)-n,"%s%u:%08X:%u",i?",":"",i,(unsigned)p.keys[i],(unsigned)p.states[i]);
            if(k<0 || static_cast<size_t>(k)>=sizeof(line)-n) return;
            n+=k;
        }
        std::fprintf(stderr,"%s\n",line);
    });
}
