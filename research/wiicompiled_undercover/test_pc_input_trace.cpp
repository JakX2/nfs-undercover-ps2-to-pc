#include "pc_input_trace.h"
#include <cassert>
#include <thread>
#include <vector>
int main() {
    UcInputTraceCounter c;
    assert(c.observe(0)); assert(!c.observe(0)); assert(!c.observe(999));
    assert(c.observe(1000)); assert(!c.observe(500)); assert(c.observe(2000));
    assert(c.calls==6);
    UcInputTraceCounter concurrent;
    std::atomic<unsigned> reports{0};
    std::vector<std::thread> threads;
    for(int i=0;i<8;++i) threads.emplace_back([&]{for(int j=0;j<10000;++j) if(concurrent.observe(50)) ++reports;});
    for(auto& t:threads)t.join();
    assert(reports==1 && concurrent.calls==80000);
    uc_input_trace<0x80001234u>(0x80001238u);
    std::puts("UC_INPUT_TRACE_TEST passed");
}
