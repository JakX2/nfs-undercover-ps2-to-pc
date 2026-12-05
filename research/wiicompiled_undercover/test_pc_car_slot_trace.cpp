#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t car=0x80030000, a=0x80040000, b=0x80041000, c=0x80042000, solid=0x80050000;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned reads=0, calls=0;
    auto rd=[&](uint32_t x){assert(ram(x,4)); ++reads; return mem[x];};
    SlotTraceState state;
    auto emit=[&](unsigned slot,SlotModel x,SlotModel y,SlotModel z){
        ++calls;
        if (slot==0) {
            assert(x.state==3&&x.hash==10&&y.state==2&&y.hash==11&&z.state==4&&z.hash==12);
        } else {
            assert(slot==89&&x.state==1&&x.hash==0&&y.state==0&&z.state==0);
        }
    };
    mem[car+0x48c0]=a|1; mem[car+0x48c4]=b; mem[car+0x48c8]=c;
    mem[a+8]=10; mem[b+8]=11; mem[c+8]=12;
    mem[a+12]=solid; mem[c+12]=0xffffffffu;
    mem[car+0x48c0+20*89]=0xfffffffc;
    assert(!sample_regular_slots(state,64,car,rd,emit)&&reads==0);
    assert(!sample_regular_slots(state,48,0xffffffffu,rd,emit)&&reads==0);
    assert(sample_regular_slots(state,48,car,rd,emit)&&calls==2);
    const auto before=reads;
    assert(!sample_regular_slots(state,48,car,rd,emit)&&reads==before&&calls==2);
    assert(sample_regular_slots(state,47,car,rd,emit)&&calls==4);
    assert(slot_model(0xffffffffu,rd).state==1);
    const char* flag=std::getenv("UC_PC_CAR_SLOT_TRACE");
    assert(slot_trace_enabled()==(flag && std::strcmp(flag,"1")==0));
}
