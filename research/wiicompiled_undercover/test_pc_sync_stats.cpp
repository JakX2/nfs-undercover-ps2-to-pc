#include "pc_sync_stats.h"
#include <cassert>
#include <thread>
int main() {
    using namespace uc_sync;
    Duration d; d.add(100);d.add(300);auto a=d.take();
    assert(a.count==2 && a.ns==400 && a.max_ns==300 && d.count==0);
    SharedDuration s; std::thread t([&]{for(int i=0;i<10000;++i)s.add(7);});
    uint64_t n=0,ns=0; for(int i=0;i<1000;++i){auto q=s.take();n+=q.count;ns+=q.ns;assert(q.ns==q.count*7);}
    t.join();a=s.take();assert(n+a.count==10000 && ns+a.ns==70000);
    Selection v;v.record(true,false,3,3);v.record(true,false,2,3);v.record(true,true,3,3);v.record(false,false,0,3);
    v.retrace(10,13);v.retrace(UINT32_MAX,1);auto r=v.take();
    assert(r.attempts==4 && r.fallback==1 && r.missing==1 && r.older==1 && r.coalesced==3);
    PeekStats p;p.sample(0,0,true);p.begin();for(unsigned y=12;y<20;++y)for(unsigned x=31;x<39;++x)p.sample(x,y,true);
    p.begin();p.sample(0,0,false);p.sample(639,527,true);p.sample(640,0,true);p.begin();p.begin();
    auto z=p.take();assert(z.snapshots==3 && z.depth==65 && z.color==1 && z.invalid==1 && z.depth_only==1 && z.small==1 && z.max_peeks==64 && z.max_area==640*528);
    p.sample(1,1,true);p.begin();z=p.take();assert(z.snapshots==1 && z.small==1 && z.depth_only==1 && z.max_area==1);
}
