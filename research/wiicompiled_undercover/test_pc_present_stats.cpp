#include "pc_present_stats.h"
#include <cassert>
int main() {
    UcPresentStats s;
    s.record(true,0); s.record(false,1); s.record(true,1);
    s.record(true,1); s.record(true,3); s.record(false,4);
    auto a=s.take();
    assert(a.swaps==4 && a.changed==2 && a.repeats==1 && a.empty==1 && a.failed==2);
    s.record(true,3); s.record(true,2); s.record(true,0); s.record(true,2);
    a=s.take();
    assert(a.swaps==4 && a.changed==2 && a.repeats==1 && a.empty==1 && !a.failed);
    a=s.take(); assert(!a.swaps && !a.changed && !a.repeats && !a.empty && !a.failed);
}
