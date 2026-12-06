#include "pc_frame_pacing.h"
#include <cassert>
using namespace uc_pacing;
int main(){
    Stats s;constexpr uint64_t ms=1000000;
    s.record(true,1,0,1*ms); // no preceding interval
    s.record(true,1,16*ms,17*ms); // repeat, no changed gap
    s.record(true,2,33*ms,34*ms); // changed gap 33ms
    s.record(false,3,40*ms,42*ms);
    s.record(true,3,69*ms,70*ms); // 36ms gap includes failed attempt
    auto a=s.take();assert(a.swap_call.count==5&&a.swap_call.total_ns==6*ms);
    assert(a.swap_gap.count==3&&a.swap_gap.total_ns==69*ms&&a.swap_gap.over20==1&&a.swap_gap.over33==1);
    assert(a.changed_gap.count==2&&a.changed_gap.total_ns==69*ms&&a.changed_gap.max_ns==36*ms);
    s.record(true,3,80*ms,90*ms); // exactly 20ms, no over20
    s.record(true,0,100*ms,101*ms); // empty resets changed timeline
    s.record(true,3,110*ms,111*ms);
    s.record(true,4,162*ms,163*ms); // 52ms
    a=s.take();assert(a.swap_gap.count==4&&a.swap_gap.over20==1&&a.swap_gap.over50==1);
    assert(a.changed_gap.count==1&&a.changed_gap.max_ns==52*ms&&a.changed_gap.over50==1);
    assert(s.take().swap_gap.count==0);s.reset();s.record(true,4,0,0);
    a=s.take();assert(a.swap_call.count==1&&!a.swap_gap.count&&!a.changed_gap.count);
    s.record(true,5,0,33333333);a=s.take();assert(a.changed_gap.over20==1&&!a.changed_gap.over33);
}
