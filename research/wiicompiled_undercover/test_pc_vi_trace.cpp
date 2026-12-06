#include "pc_vi_trace.h"
#include <cassert>
#include <cstring>
#include <thread>
#include <string>
#include <sstream>
int main(){
    uc_vi_trace::Recorder t;std::atomic<uint32_t> addr{0},r{0};
    t.request(addr,r,1);t.retrace(r,addr);assert(addr==1&&r==1&&t.select(addr,r,1,0).seq==0);
    FILE* f=std::tmpfile();assert(f);t.start();t.retrace(r,addr);t.copy(r,2,1);
    auto c=t.select(addr,r,2,1);assert(c.address==1&&c.seq==3);
    t.request(addr,r,2);t.swap(r,1,0,1,c.seq,true);uint64_t lost=0;assert(t.drain(f,lost)&&!lost);
    std::rewind(f);char line[256];unsigned n=0;while(std::fgets(line,sizeof line,f))++n;assert(n==5);std::fclose(f);
    f=std::tmpfile();assert(f);std::thread a([&]{for(unsigned i=0;i<5000;++i)t.request(addr,r,i);});
    std::thread b([&]{for(unsigned i=0;i<5000;++i)t.retrace(r,addr);});a.join();b.join();
    assert(t.drain(f,lost)&&lost==1808);std::rewind(f);n=0;uint64_t seq=5,ns=0;
    while(std::fgets(line,sizeof line,f)){unsigned long long s,time;assert(std::sscanf(line,"%llu,%llu,",&s,&time)==2);assert(s==seq+1&&time>=ns);seq=s;ns=time;++n;}
    assert(n==8192);t.stop();t.request(addr,r,42);assert(addr==42);assert(t.drain(f,lost)&&!lost);std::fclose(f);
}
