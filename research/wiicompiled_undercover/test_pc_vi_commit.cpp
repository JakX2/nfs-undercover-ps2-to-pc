#include "pc_vi_commit.h"
#include <cassert>
#include <thread>
using namespace uc_vi_commit;
int main(){
    const bool on=enabled();
    // Renderer wake callback is optional; no shared guest state is changed.
    published=1;committed=0;
    {Handler h;acknowledge(0x38,0x8000,0);h.seal();h.commit();assert(committed==0);}
    {Handler h;acknowledge(0x30,0x0000,0);h.seal();h.commit();assert(committed==0);}
    {Handler h;acknowledge(0x30,0x8000,0x8000);h.seal();h.commit();assert(committed==0);}
    {Handler h;acknowledge(0x30,0x8000,0);h.seal();h.commit();assert(committed==(on?1u:0u));assert(!current);}
    published=2;
    {Handler h;acknowledge(0x34,0x8000,0);h.seal();published=3;acknowledge(0x30,0x8000,0);h.commit();assert(committed==(on?1u:0u));}
    std::thread guest([]{Handler h;acknowledge(0x34,0x8000,0);h.seal();h.commit();});guest.join();
    assert(committed==(on?3u:0u));assert(!current);
    {Handler h;acknowledge(0x30,0x8000,0);}assert(!current); // early return
    Gate g;using D=Gate::Decision;
    assert(g.decide(1,1,1,0)==D::none);
    assert(g.decide(2,1,1,100)==D::defer);
    assert(g.decide(2,1,2,200)==D::commit);g.consume(D::commit,200);
    assert(g.decide(3,2,2,1000)==D::defer);
    assert(g.decide(4,2,3,2000)==D::defer); // new retrace does not restart timeout
    assert(g.decide(4,2,3,3001000)==D::timeout);g.consume(D::timeout,3001000);
    assert(g.decide(5,4,5,3002000)==D::commit);g.consume(D::commit,3002000);
    auto c=g.take();assert(c.committed==2&&c.timeouts==1&&c.waited==2&&c.max_wait_ns==3000000);
    assert(g.take().committed==0);
}
