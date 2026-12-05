#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,car=0x80030000,a=0x80040000,b=0x80041000,c=0x80042000;
    constexpr uint32_t sa=0x80050000,sb=0x80051000,sc=0x80052000;
    std::unordered_map<uint32_t,uint32_t> mem;
    auto rd=[&](uint32_t x){assert(ram(x,4));return mem[x];};
    const char* flag=std::getenv("UC_PC_CAR_TIRE_LOD");
    const bool enabled=flag&&std::strcmp(flag,"pilot-b")==0;
    assert(tire_pilot_enabled()==enabled);
    mem[ride]=48;mem[ride+0x478]=4;mem[ride+12]=mem[ride+20]=4;
    mem[car+0x3f0]=ride;mem[car+0x6cd0]=4;mem[ride+0x2c]=2;
    mem[a+8]=0x751e2f6d;mem[b+8]=0x751e2f6e;mem[c+8]=0x751e2f6f;
    mem[a+12]=sa;mem[b+12]=sb;mem[c+12]=sc;
    for(unsigned slot:{84u,85u}) {
        mem[car+0x48c0+20*slot]=a;
        mem[car+0x48c4+20*slot]=b|1;
        mem[car+0x48c8+20*slot]=c;
    }
    auto choose=[&](uint32_t id=48,uint32_t bb=0,uint32_t tb=0,uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu,Mode m=Mode::traffic_a_all){
        mem[ride]=id;return select(m,car,bb,tb,rd,bb,tb,fb,ft);
    };
    assert(tire_b_pilot(car,ride,rd)==TirePilot::promoted);
    auto s=choose();assert(s.body==0&&s.tire==(enabled?1u:2u));
    s=choose(47);assert(s.body==0&&s.tire==2);
    s=choose(48,1,1);assert(s.body==3&&s.tire==3);
    s=choose(48,0,1);assert(s.body==0&&s.tire==3);
    s=choose(48,1,0);assert(s.body==3&&s.tire==2);
    s=choose(48,0,0,0,0xffffffffu);assert(s.body==2&&s.tire==2);
    s=choose(48,0,0,0xffffffffu,2);assert(s.body==0&&s.tire==2);
    s=choose(48,0,0,0xffffffffu,0xffffffffu,Mode::traffic_a);assert(s.body==0&&s.tire==2);
    for(uint32_t cap:{0u,1u,5u,0xffffffffu}) {mem[ride+0x2c]=cap;assert(tire_b_pilot(car,ride,rd)==TirePilot::cap_rejected);assert(choose().tire==2);}
    for(uint32_t cap:{2u,3u,4u}) {mem[ride+0x2c]=cap;assert(tire_b_pilot(car,ride,rd)==TirePilot::promoted);}
    mem[ride+0x2c]=2;
    mem[b+12]=sc;assert(tire_b_pilot(car,ride,rd)==TirePilot::model_rejected);assert(choose().tire==2);
    mem[b+12]=sb;mem[b+8]=123;assert(tire_b_pilot(car,ride,rd)==TirePilot::model_rejected);assert(choose().tire==2);
    mem[b+8]=0x751e2f6e;mem[car+0x48c4+20*85]=0;assert(tire_b_pilot(car,ride,rd)==TirePilot::model_rejected);assert(choose().tire==2);
    mem[car+0x48c4+20*85]=b;mem[b+12]=0xffffffffu;assert(tire_b_pilot(car,ride,rd)==TirePilot::model_rejected);assert(choose().tire==2);
    mem[b+12]=sb;assert(choose().tire==(enabled?1u:2u));
    assert(tire_b_pilot(0,ride,rd)==TirePilot::cap_rejected);
}
