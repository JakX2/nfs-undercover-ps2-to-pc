#pragma once
#include "gx_write_watch_epochs.h"
#include "gx_write_watch_shadow.h"
#include "gx_exact_equal.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#ifndef NOMINMAX
#define NOMINMAX
#endif
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>

extern uint8_t* g_mem;

// Diagnostic only. Never changes the exact snapshot result. All calls are
// on the serialized GX snapshot path; guest writers may run concurrently.
class UcGxWriteWatch {
    static constexpr size_t page = 4096, minimum = 64u << 10;
    struct Range { size_t first, count; };
    bool active = [] { const char* s = std::getenv("UC_GX_WRITE_WATCH"); return s && std::strcmp(s,"1")==0; }();
    UcWriteWatchEpochs epochs{active ? (size_t(1)<<20) : 0};
    const bool phase2 = [] { const char* s = std::getenv("UC_GX_WRITE_WATCH_PHASE2"); return s && std::strcmp(s,"1")==0; }();
    UcWatchShadow shadow;
    std::vector<void*> addresses;
    uint64_t queries=0, query_ns=0, eligible=0, candidates=0, candidate_bytes=0, false_clean=0, errors=0;
    bool range(const uint8_t* src, size_t n, Range& out) const {
        if (!active || n < minimum || !g_mem) return false;
        uintptr_t p=reinterpret_cast<uintptr_t>(src), b=reinterpret_cast<uintptr_t>(g_mem);
        if (p < b) return false;
        size_t a=p-b;
        bool mem1=a>=0x80000000u && a<0x81800000u && n<=0x81800000u-a;
        bool mem2=a>=0x90000000u && a<0x94000000u && n<=0x94000000u-a;
        if (!mem1 && !mem2) return false;
        out={a/page,(a+n-1)/page-a/page+1};
        return true;
    }
    bool fail() { ++errors; active=false; return false; }
    bool poll(Range r) {
        addresses.resize(r.count);
        ULONG_PTR count=addresses.size(); ULONG granularity=0;
        auto start=std::chrono::steady_clock::now();
        UINT status=GetWriteWatch(WRITE_WATCH_FLAG_RESET,g_mem+r.first*page,r.count*page,addresses.data(),&count,&granularity);
        ++queries;
        query_ns+=std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-start).count();
        if (status || granularity!=page || count>addresses.size()) return fail();
        uintptr_t base=reinterpret_cast<uintptr_t>(g_mem);
        for (size_t i=0;i<count;++i) {
            uintptr_t p=reinterpret_cast<uintptr_t>(addresses[i]);
            if (p<base || (p-base)%page) return fail();
            size_t index=(p-base)/page;
            if (index<r.first || index-r.first>=r.count || !epochs.mark(index)) return fail();
        }
        return true;
    }
public:
    struct Token { const uint8_t* src=nullptr; size_t size=0; uint64_t epoch=0; };
    Token save(const uint8_t* src,size_t n) {
        Range r{};
        if (!range(src,n,r) || !poll(r)) return {};
        return {src,n,epochs.now()};
    }
    void check(Token token,const uint8_t* src,size_t n,bool same) {
        Range r{};
        if (token.src!=src || token.size!=n || !range(src,n,r) || !poll(r)) return;
        ++eligible;
        if (epochs.clean(r.first,r.count,token.epoch)) {
            ++candidates; candidate_bytes+=n;
            if (!same) ++false_clean;
        }
    }
    bool compare(Token token,const uint8_t* src,size_t n,const uint8_t* saved) {
        auto exact=[&]{return uc_exact::equal(saved,src,n);};
        if (!active) return exact();
        if (!phase2) {
            const bool same=exact();
            check(token,src,n,same);
            return same;
        }
        Range r{};
        if (token.src!=src || token.size!=n || !range(src,n,r)) return exact();
        // RESET is performed by GetWriteWatch itself, never a separate call.
        // Overlapping snapshots retain the shared page epochs.
        auto probe=[&] {
            if (!active || !poll(r)) return UcWatchProbe::unavailable;
            return epochs.clean(r.first,r.count,token.epoch)?UcWatchProbe::clean:UcWatchProbe::dirty;
        };
        return shadow.compare(n,probe,exact);
    }
    void report() const {
        if (phase2 && shadow.attempted) {
            const auto& s=shadow;
            std::fprintf(stderr,"UC_GX_WRITE_WATCH_PHASE2 attempted=%llu eligible=%llu candidates=%llu candidate_bytes=%llu pre_ms=%.3f exact_ms=%.3f post_ms=%.3f mismatch=%llu post_dirty=%llu post_failed=%llu stable=%llu stable_bytes=%llu stable_exact_ms=%.3f stable_mismatch=%llu\n",
                (unsigned long long)s.attempted,(unsigned long long)s.eligible,(unsigned long long)s.candidates,(unsigned long long)s.candidate_bytes,
                s.pre_ns/1e6,s.exact_ns/1e6,s.post_ns/1e6,(unsigned long long)s.mismatch,
                (unsigned long long)s.post_dirty,(unsigned long long)s.post_failed,(unsigned long long)s.stable,
                (unsigned long long)s.stable_bytes,s.stable_ns/1e6,(unsigned long long)s.stable_mismatch);
        }
        if (!queries && !errors) return;
        std::fprintf(stderr,"UC_GX_WRITE_WATCH queries=%llu query_ms=%.3f eligible=%llu candidates=%llu candidate_bytes=%llu false_clean=%llu errors=%llu active=%d\n",
            (unsigned long long)queries,query_ns/1e6,(unsigned long long)eligible,(unsigned long long)candidates,
            (unsigned long long)candidate_bytes,(unsigned long long)false_clean,(unsigned long long)errors,int(active));
    }
};
inline UcGxWriteWatch& uc_gx_write_watch() { static UcGxWriteWatch watch; return watch; }
