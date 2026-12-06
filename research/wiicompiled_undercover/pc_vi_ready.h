#pragma once
#include <cstdint>

namespace uc_vi {
struct Counts {
    uint64_t repeats_no_copy=0,repeats_new_copy=0,repeats_addr_changed=0;
    uint64_t early_normal=0,early_readback=0,readback_pending=0;
    uint64_t copies=0,copy_gap_n=0,copy_gap_ns=0,copy_gap_max_ns=0,copy_gap_over33=0;
    uint64_t queue_n=0,queue_ns=0,queue_max_ns=0;
    uint64_t selected_n=0,selected_ns=0,selected_max_ns=0;
};
struct State {
    Counts counts{};
    uint64_t previous_generation=0,previous_latest=0,previous_copy_ns=0;
    uint32_t previous_address=0;
    bool previous_copy=false;
    bool ready(bool enabled,bool pending,bool found,uint64_t generation) const {
        return enabled && pending && found && generation && generation>previous_generation;
    }
    void defer(bool readback) { if(readback) ++counts.early_readback; else ++counts.early_normal; }
    void copy(uint64_t now) {
        ++counts.copies;
        if(previous_copy && now>=previous_copy_ns) {
            const auto dt=now-previous_copy_ns;
            ++counts.copy_gap_n;counts.copy_gap_ns+=dt;
            if(dt>counts.copy_gap_max_ns)counts.copy_gap_max_ns=dt;
            if(dt>33333333)++counts.copy_gap_over33;
        }
        previous_copy=true;previous_copy_ns=now;
    }
    void queue(uint64_t ns) {
        ++counts.queue_n;counts.queue_ns+=ns;
        if(ns>counts.queue_max_ns)counts.queue_max_ns=ns;
    }
    void selected(uint64_t ns) {
        ++counts.selected_n;counts.selected_ns+=ns;
        if(ns>counts.selected_max_ns)counts.selected_max_ns=ns;
    }
    void swap(bool ok,uint64_t gen,uint64_t latest,uint32_t address,bool profile) {
        if(!ok)return;
        if(profile && gen && gen==previous_generation) {
            if(latest==previous_latest)++counts.repeats_no_copy;
            else ++counts.repeats_new_copy;
            if(address!=previous_address)++counts.repeats_addr_changed;
        }
        previous_generation=gen;previous_latest=latest;previous_address=address;
    }
    Counts take(){auto result=counts;counts={};return result;}
};
} // namespace uc_vi
