#pragma once
#include <cstdint>
#include <chrono>

namespace uc_pacing {
// Host steady-clock diagnostics, not monitor scanout timestamps.
struct Span {
    uint64_t count=0,total_ns=0,max_ns=0,over20=0,over33=0,over50=0;
    void add(uint64_t ns) {
        ++count;total_ns+=ns;if(ns>max_ns)max_ns=ns;
        if(ns>20000000)++over20;
        if(ns>33333333)++over33;
        if(ns>50000000)++over50;
    }
    double mean_ms() const { return count?double(total_ns)/double(count)/1e6:0.; }
    double max_ms() const { return double(max_ns)/1e6; }
};
struct Stats {
    struct Interval { Span swap_call,swap_gap,changed_gap; } interval;
    uint64_t last_swap=0,last_changed=0,last_generation=0;
    bool have_swap=false,have_changed=false;
    void record(bool ok,uint64_t generation,uint64_t start,uint64_t end) {
        // Failed attempts still contribute to CPU swap call cost.
        if(end>=start)interval.swap_call.add(end-start);
        if(!ok)return;
        if(have_swap && end>=last_swap)interval.swap_gap.add(end-last_swap);
        have_swap=true;last_swap=end;
        if(!generation){have_changed=false;last_generation=0;return;}
        if(!have_changed || generation!=last_generation) {
            if(have_changed && end>=last_changed)interval.changed_gap.add(end-last_changed);
            last_changed=end;last_generation=generation;have_changed=true;
        }
    }
    Interval take(){const auto result=interval;interval={};return result;}
    void reset(){*this={};}
};
} // namespace uc_pacing
