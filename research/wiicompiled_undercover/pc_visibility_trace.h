#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace uc_visibility {
inline bool enabled() {
    static const bool on=[] { const char* s=std::getenv("UC_VISIBILITY_TRACE"); return s && std::strcmp(s,"1")==0; }();
    return on;
}
inline std::atomic<uint64_t> next{0};
inline thread_local uint64_t parent=0;
constexpr uint64_t limit=30000;
using Clock=std::chrono::steady_clock;
template<class Context> class Scope {
    Context& c;
    const char* name;
    uint64_t seq=0, outer=0;
    uint32_t args[4]{}, lr=0;
    Clock::time_point start{};
public:
    Scope(Context& ctx,const char* label):c(ctx),name(label) {
        if(!enabled()) return;
        const auto id=next.fetch_add(1,std::memory_order_relaxed)+1;
        if(id>limit) {
            if(id==limit+1) std::fprintf(stderr,"UC_VISIBILITY_TRACE limit=%llu\n",(unsigned long long)limit);
            return;
        }
        seq=id;outer=parent;parent=seq;
        for(unsigned i=0;i<4;++i) args[i]=uint32_t(c.r[3+i]);
        lr=uint32_t(c.lr);start=Clock::now();
    }
    Scope(const Scope&)=delete;
    Scope& operator=(const Scope&)=delete;
    ~Scope() {
        if(!seq) return;
        parent=outer;
        const auto us=std::chrono::duration_cast<std::chrono::microseconds>(Clock::now()-start).count();
        std::fprintf(stderr,"UC_VISIBILITY seq=%llu parent=%llu fn=%s lr=%08x r3=%08x r4=%08x r5=%08x r6=%08x exit_r3=%08x us=%lld\n",
            (unsigned long long)seq,(unsigned long long)outer,name,unsigned(lr),unsigned(args[0]),unsigned(args[1]),unsigned(args[2]),unsigned(args[3]),unsigned(c.r[3]),(long long)us);
    }
};
}
