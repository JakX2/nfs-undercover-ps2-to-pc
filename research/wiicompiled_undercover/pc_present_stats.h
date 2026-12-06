#pragma once
#include <cstdint>

// Render-thread-only counts. A changed XFB generation is a proxy for fresh
// output, not proof of distinct pixels or compositor/display refreshes.
struct UcPresentStats {
    struct Interval {
        uint64_t swaps=0, changed=0, repeats=0, empty=0, failed=0;
    } interval;
    uint64_t last_generation=0;
    void record(bool success,uint64_t generation) {
        if(!success) { ++interval.failed; return; }
        ++interval.swaps;
        if(!generation) { ++interval.empty; last_generation=0; }
        else if(generation==last_generation) ++interval.repeats;
        else { ++interval.changed; last_generation=generation; }
    }
    Interval take() {
        const auto result=interval;
        interval={};
        return result;
    }
};
