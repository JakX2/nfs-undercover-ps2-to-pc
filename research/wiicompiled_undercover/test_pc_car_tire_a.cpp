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
    const bool ea=flag&&std::strcmp(flag,"pilot-a")==0;
    const bool eb=flag&&std::strcmp(flag,"pilot-b")==0;
    assert(tire_a_pilot_enabled()==ea&&tire_pilot_enabled()==eb);
    mem[ride]=48;mem[ride+0x478]=4;mem[ride+12]=mem[ride+20]=4;
    mem[car+0x3f0]=ride;mem[car+0x6cd0]=4;mem[ride+0x2c]=3;
    mem[a+8]=0x751e2f6d;mem[b+8]=0x751e2f6e;mem[c+8]=0x751e2f6f;
    mem[a+12]=sa;mem[b+12]=sb;mem[c+12]=sc;
    for(unsigned slot:{84u,85u}) {
        mem[car+0x48c0+20*slot]=a|1;
        mem[car+0x48c4+20*slot]=b|2;
        mem[car+0x48c8+20*slot]=c;
    }
    auto choose=[&](uint32_t bb=0,uint32_t tb=0,uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu,Mode m=Mode::traffic_a_all){
        return select(m,car,bb,tb,rd,bb,tb,fb,ft);
    };
    assert(tire_a_pilot(car,ride,rd)==0);
    auto s=choose();assert(s.body==0&&s.tire==(ea?0u:eb?1u:2u));
    s=choose(1,1);assert(s.body==3&&s.tire==3);
    s=choose(0,1);assert(s.body==0&&s.tire==3);
    s=choose(1,0);assert(s.body==3&&s.tire==2);
    s=choose(0,0,0,0xffffffffu);assert(s.body==2&&s.tire==2);
    s=choose(0,0,0xffffffffu,2);assert(s.body==0&&s.tire==2);
    s=choose(0,0,0xffffffffu,0xffffffffu,Mode::traffic_a);assert(s.body==0&&s.tire==2);
    s=select(Mode::traffic_a_all,car,0,1,rd,0,0);assert(s.body==0&&s.tire==(eb?1u:2u));
    for(uint32_t cap:{0u,1u,5u,0xffffffffu}) {mem[ride+0x2c]=cap;assert(tire_a_pilot(car,ride,rd)==2);assert(choose().tire==2);}
    for(uint32_t cap:{2u,3u,4u}) {mem[ride+0x2c]=cap;assert(tire_a_pilot(car,ride,rd)==0);}
    mem[ride+0x2c]=3;
    for(uint32_t solid:{sb,sc}) {mem[a+12]=solid;assert(tire_a_pilot(car,ride,rd)==1);assert(choose().tire==(ea||eb?1u:2u));}
    mem[a+12]=0;assert(tire_a_pilot(car,ride,rd)==1);
    mem[a+12]=sa;mem[a+8]=123;assert(tire_a_pilot(car,ride,rd)==1);assert(choose().tire==(ea||eb?1u:2u));
    mem[a+8]=0x751e2f6d;mem[car+0x48c0+20*85]=0;assert(tire_a_pilot(car,ride,rd)==1);
    mem[car+0x48c0+20*85]=a;mem[b+12]=sc;assert(tire_a_pilot(car,ride,rd)==2);assert(choose().tire==2);
    mem[b+12]=sb;mem[ride+16]=1;assert(tire_a_pilot(car,ride,rd)==2);
    mem[ride+16]=0;mem[ride]=47;assert(tire_a_pilot(car,ride,rd)==2);assert(choose().tire==2);
    mem[ride]=48;mem[ride+0x478]=3;assert(tire_a_pilot(car,ride,rd)==2);
    assert(tire_a_pilot(0,ride,rd)==2&&tire_a_pilot(car,0,rd)==2);
}
