#include "pc_eatrax_trace.h"
#include <cassert>
#include <thread>
#include <array>
int main(int argc,char** argv) {
    assert(argc==2);
    assert(uc_eatrax_trace_enabled()==(std::strcmp(argv[1],"on")==0));
    UcEATraxTraceLimit limit;
    std::atomic<unsigned> accepted{0};
    std::array<std::thread,8> threads;
    for(auto& t:threads) t=std::thread([&] {
        for(unsigned i=0;i<1000;++i) if(limit.accept()) ++accepted;
    });
    for(auto& t:threads) t.join();
    assert(accepted==128 && limit.count==128 && !limit.accept());
    for(unsigned i=0;i<256;++i) {
        uc_eatrax_trace<UcEATraxTrace::Init>(1,2,3,4);
        uc_eatrax_trace<UcEATraxTrace::Class>(1,2,3,4);
        uc_eatrax_trace<UcEATraxTrace::Licensed>(1,2,3,4);
        uc_eatrax_trace<UcEATraxTrace::Chyron>(1,2,3,4);
    }
}
