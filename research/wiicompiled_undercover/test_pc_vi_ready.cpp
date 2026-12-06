#include "pc_vi_ready.h"
#include <cassert>
int main(){
    uc_vi::State s;constexpr uint64_t ms=1000000;
    assert(!s.ready(false,true,true,1));assert(!s.ready(true,false,true,1));
    assert(!s.ready(true,true,false,1));assert(!s.ready(true,true,true,0));
    assert(s.ready(true,true,true,1));
    s.copy(0);s.swap(true,1,1,7,true);
    assert(!s.ready(true,true,true,1));assert(s.ready(true,true,true,2));
    s.swap(true,1,1,7,true);s.copy(40*ms);s.swap(true,1,2,7,true);
    s.swap(false,2,2,8,true);assert(s.ready(true,true,true,2));
    s.swap(true,1,2,8,true);s.defer(false);s.defer(true);s.queue(3*ms);s.selected(4*ms);
    auto c=s.take();assert(c.repeats_no_copy==2&&c.repeats_new_copy==1&&c.repeats_addr_changed==1);
    assert(c.copies==2&&c.copy_gap_n==1&&c.copy_gap_ns==40*ms&&c.copy_gap_over33==1);
    assert(c.early_normal==1&&c.early_readback==1&&c.queue_n==1&&c.selected_n==1);
    assert(c.queue_ns==3*ms&&c.selected_ns==4*ms);
    s.copy(50*ms);s.swap(true,0,3,0,true);assert(s.ready(true,true,true,1));
    s.swap(true,1,3,7,true);s.swap(true,1,3,7,false);
    c=s.take();assert(c.copy_gap_n==1&&c.copy_gap_ns==10*ms&&!c.repeats_no_copy);
    assert(!s.take().copies);s.swap(true,4,4,7,false);assert(!s.ready(true,true,true,3));
}
