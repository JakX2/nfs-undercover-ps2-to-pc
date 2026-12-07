#include "pc_input_observe.h"
#include <cassert>
#include <map>
int main() {
    std::map<uint32_t,uint32_t> words{{0x80700000u-0x2460u,0x90000000u},{0x90000028u,3},{0x80700000u-0x2420u,0}};
    auto r32=[&](uint32_t a){assert(uc_input_word_address(a));return words[a];};
    auto r8=[](uint32_t a){assert(a==0x8000005cu);return uint8_t(2);};
    auto s=uc_input_sample(0x80700000u,0x80000000u,r32,r8);
    assert(s.sim==3 && s.inhibit==0 && s.device==2);
    UcInputChanges changes;
    assert(changes.observe(s) && !changes.observe(s));
    words[0x90000028u]=4;
    s=uc_input_sample(0x80700000u,0x80000000u,r32,r8);
    assert(s.sim==4 && changes.observe(s));
    s.package[0]='A'; assert(changes.observe(s));
    words[0x80700000u-0x2460u]=0;
    assert(uc_input_sample(0x80700000u,0,r32,r8).sim==0);
    words[0x80700000u-0x2460u]=0xfffffffcu;
    assert(uc_input_sample(0x80700000u,0,r32,r8).sim==0xffffffffu);
    assert(uc_input_sample(0,0,r32,r8).sim==0xffffffffu);
    for (unsigned i=0;i<300;++i) {s.sim=i; changes.observe(s);}
    assert(changes.count==256);
    UcInputPromptHistory history;
    for (unsigned i=0;i<512;++i) {UcInputPromptKey k{1,2,i,0,4}; assert(history.observe(k)); assert(!history.observe(k));}
    assert(!history.observe({1,2,512,0,4}));
    uint32_t result=0;
    {UcInputPromptScope scope{true,1,2,3,4,result};result=5;}
    std::puts("UC_INPUT_OBSERVE_TEST passed");
}
