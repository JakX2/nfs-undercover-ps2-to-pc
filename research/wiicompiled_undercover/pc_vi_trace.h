#pragma once
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <mutex>
#include <vector>

namespace uc_vi_trace {
struct Event {
    uint64_t seq,ns;
    const char* kind;
    uint32_t retrace,address,other;
    uint64_t generation,latest,link;
    unsigned ok;
};
struct Choice { uint32_t address; uint64_t seq; };
// The mutex orders trace events and their actual atomic operations, never GL
// work or file I/O. Only the renderer drains/writes; disabled path is unchanged.
class Recorder {
    using Clock=std::chrono::steady_clock;
    std::mutex mx;
    std::atomic<bool> enabled{false};
    std::vector<Event> pending, batch;
    uint64_t sequence=0,dropped=0;
    Clock::time_point origin{};
    static constexpr size_t capacity=8192;
    uint64_t add(const char* kind,uint32_t r,uint32_t a,uint32_t other=0,
                 uint64_t gen=0,uint64_t latest=0,uint64_t link=0,unsigned ok=1) {
        if(!active())return 0;
        const auto seq=++sequence;
        if(pending.size()==capacity){++dropped;return seq;}
        const auto ns=uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-origin).count());
        pending.push_back({seq,ns,kind,r,a,other,gen,latest,link,ok});
        return seq;
    }
public:
    bool active() const { return enabled.load(std::memory_order_relaxed); }
    void start() { std::lock_guard<std::mutex> l(mx);pending.reserve(capacity);batch.reserve(capacity);origin=Clock::now();enabled.store(true); }
    void stop() { std::lock_guard<std::mutex> l(mx);enabled.store(false); }
    void request(std::atomic<uint32_t>& addr,const std::atomic<uint32_t>& retraces,uint32_t a) {
        if(!active()){addr.store(a);return;}
        std::lock_guard<std::mutex> l(mx);const auto old=addr.load();addr.store(a);
        add("request",retraces.load(),a,old);
    }
    void retrace(std::atomic<uint32_t>& retraces,const std::atomic<uint32_t>& addr) {
        if(!active()){retraces.fetch_add(1);return;}
        std::lock_guard<std::mutex> l(mx);const auto r=retraces.fetch_add(1)+1;
        add("retrace",r,addr.load());
    }
    void copy(uint32_t r,uint32_t a,uint64_t gen) {
        if(!active())return;
        std::lock_guard<std::mutex> l(mx);add("copy",r,a,0,gen,gen);
    }
    Choice select(const std::atomic<uint32_t>& addr,const std::atomic<uint32_t>& retraces,uint32_t consumed,uint64_t latest) {
        if(!active())return {addr.load(),0};
        std::lock_guard<std::mutex> l(mx);const auto a=addr.load();
        return {a,add("select",retraces.load(),a,consumed,0,latest)};
    }
    void swap(uint32_t r,uint32_t a,uint64_t gen,uint64_t latest,uint64_t link,bool ok) {
        if(!active())return;
        std::lock_guard<std::mutex> l(mx);add("swap",r,a,0,gen,latest,link,unsigned(ok));
    }
    // Renderer only. Swapping the two reserved buffers avoids file I/O under mx.
    bool drain(FILE* file,uint64_t& lost) {
        {std::lock_guard<std::mutex> l(mx);pending.swap(batch);lost=dropped;dropped=0;}
        bool ok=true;
        for(const auto& e:batch) {
            if(std::fprintf(file,"%llu,%llu,%s,%u,%u,%u,%llu,%llu,%llu,%u\n",
                (unsigned long long)e.seq,(unsigned long long)e.ns,e.kind,e.retrace,e.address,e.other,
                (unsigned long long)e.generation,(unsigned long long)e.latest,(unsigned long long)e.link,e.ok)<0){ok=false;break;}
        }
        batch.clear();return std::fflush(file)==0 && ok;
    }
};
} // namespace uc_vi_trace
