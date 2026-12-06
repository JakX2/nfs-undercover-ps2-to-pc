#pragma once
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <cstring>

namespace uc_vi_commit {
inline bool enabled() {
    static const bool on=[] { const char* s=std::getenv("UC_VI_COMMIT_SYNC"); return s && std::strcmp(s,"1")==0; }();
    return on;
}
// Clock publishes under the hardware lock; DI acknowledgement observes that epoch
// under the same lock. No guest or clock thread waits for the renderer.
inline std::atomic<uint32_t> published{0}, committed{0};
using Wake=void(*)();
inline std::atomic<Wake> wake_renderer{nullptr};
struct Handler;
inline thread_local Handler* current=nullptr;
struct Handler {
    Handler* previous=nullptr;
    uint32_t epoch=0;
    bool active=false, acknowledged=false, accepting=true;
    Handler() : active(enabled()) { if(active){previous=current;current=this;} }
    Handler(const Handler&)=delete;
    Handler& operator=(const Handler&)=delete;
    void finish() { if(active){current=previous;active=false;} }
    ~Handler(){finish();}
    void seal() { accepting=false; } // before original callbacks
    void commit() {
        if(!active)return;
        // Commit before waking guest waiters, not at potentially rescheduled return.
        if(!accepting && acknowledged && published.load()==epoch) {
            committed.store(epoch);
            if(auto wake=wake_renderer.load())wake();
        }
        finish();
    }
};
inline void acknowledge(uint32_t off,uint16_t old,uint16_t value) {
    if(current && current->accepting && (off==0x30 || off==0x34) && (old&0x8000) && !(value&0x8000)) {
        current->epoch=published.load();current->acknowledged=true;
    }
}
// Renderer-owned gate. Deadline is a fail-open guard, not a fixed delay.
// A newer pending epoch must not restart an already running deadline.
struct Gate {
    enum class Decision { none, defer, commit, timeout };
    static constexpr uint64_t budget_ns=3000000;
    struct Counts { uint64_t committed=0,timeouts=0,waited=0,max_wait_ns=0; } counts;
    bool waiting=false;
    uint64_t start=0;
    Decision decide(uint32_t epoch,uint32_t seen,uint32_t done,uint64_t now) {
        if(epoch==seen){waiting=false;return Decision::none;}
        if(epoch==done)return Decision::commit;
        if(!waiting){waiting=true;start=now;}
        return now-start>=budget_ns?Decision::timeout:Decision::defer;
    }
    void consume(Decision d,uint64_t now) {
        if(d==Decision::commit)++counts.committed;
        else if(d==Decision::timeout)++counts.timeouts;
        if(waiting){++counts.waited;const auto ns=now-start;if(ns>counts.max_wait_ns)counts.max_wait_ns=ns;}
        waiting=false;
    }
    Counts take(){const auto c=counts;counts={};return c;}
};
} // namespace uc_vi_commit
