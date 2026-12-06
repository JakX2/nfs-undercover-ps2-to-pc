#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;

int main() {
    constexpr uint32_t ride=0x80010000, info=0x80020000, car=0x80030000;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned slot_reads=0,writes=0;
    auto rd=[&](uint32_t a) {
        if(a>=car+0x48c0 && a<car+0x48c0+90*20)++slot_reads;
        return mem[a];
    };
    auto wr=[&](uint32_t a,uint32_t v){++writes;mem[a]=v;};
    const char* flag=std::getenv("UC_PC_CAR_LOD_TRACE");
    const bool trace=flag && std::strcmp(flag,"1")==0;
    assert(detail_trace_enabled(Mode::traffic_a_all)==trace);
    assert(detail_trace_enabled(Mode::trace));
    mem[ride]=48;mem[ride+0x478]=4;mem[info+0x94]=2;
    mem[ride+8]=mem[ride+16]=2;mem[ride+12]=mem[ride+20]=4;
    assert(expand(Mode::traffic_a_all,ride,info,rd,wr));
    assert(writes==2 && traffic_range(ranges(ride,rd),0));
    mem[car+0x3f0]=ride;mem[car+0x6ccc]=0;mem[car+0x6cd0]=4;
    const auto s=select(Mode::traffic_a_all,car,4,4,rd,2,2);
    assert(s.body==4 && s.tire==4);
    assert(slot_reads==(trace?270u:0u));
    slot_reads=0;
    const auto repeat=select(Mode::traffic_a_all,car,4,4,rd,2,2);
    assert(repeat.body==s.body && repeat.tire==s.tire && slot_reads==0);
    // Quiet mode must retain the required nearby model-availability checks.
    const auto near=select(Mode::traffic_a_all,car,0,0,rd,0,0);
    assert(near.body==2 && near.tire==2 && slot_reads>=180);
}
