#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,car=0x80030000,a=0x80040000,b=0x80041000,c=0x80042000;
    constexpr uint32_t sa=0x80050000,sb=0x80051000,sc=0x80052000;
    const char* flag=std::getenv("UC_PC_CAR_TIRE_LOD");
    const bool enabled=flag&&std::strcmp(flag,"known-a")==0;
    assert(known_tire_a_enabled()==enabled);
    std::unordered_map<uint32_t,uint32_t> mem;
    auto rd=[&](uint32_t x){assert(ram(x,4));return mem[x];};
    for (uint32_t id=0;id<100;++id) {
        uint32_t base=0;
        switch(id) {
            case 47:base=0x89eaf957u;break;
            case 48:base=0x751e2f6du;break;
            case 50:base=0x6f765077u;break;
            case 51:base=0x94e75b43u;break;
            case 62:base=0x1c089175u;break;
            case 63:base=0x4b3161a4u;break;
        }
        assert(known_tire_a_hash(id)==base);
        if (!base) {
            mem.clear();mem[ride]=id;mem[ride+0x478]=4;mem[ride+12]=mem[ride+20]=4;
            mem[car+0x3f0]=ride;mem[car+0x6cd0]=4;mem[ride+0x2c]=3;
            assert(tire_a_known(car,ride,rd)==2);
            continue;
        }
        mem.clear();mem[ride]=id;mem[ride+0x478]=4;mem[ride+12]=mem[ride+20]=4;
        mem[car+0x3f0]=ride;mem[car+0x6cd0]=4;mem[ride+0x2c]=3;
        uint32_t fixture=base;
        mem[a+8]=fixture;mem[b+8]=fixture+1;mem[c+8]=fixture+2;
        mem[a+12]=sa;mem[b+12]=sb;mem[c+12]=sc;
        for(unsigned slot:{84u,85u}) {
            mem[car+0x48c0+20*slot]=a|1;
            mem[car+0x48c4+20*slot]=b|2;
            mem[car+0x48c8+20*slot]=c;
        }
        auto choose=[&](uint32_t bb=0,uint32_t tb=0,uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu){return select(Mode::traffic_a_all,car,bb,tb,rd,bb,tb,fb,ft);};
        auto s=choose();assert(s.body==0&&s.tire==(enabled?0u:2u));
        assert(tire_a_known(car,ride,rd)==0u);
        s=choose(1,1);assert(s.body==3&&s.tire==3);
        s=choose(2,2);assert(s.body==4&&s.tire==4);
        s=choose(0,0,0xffffffffu,2);assert(s.body==0&&s.tire==2);
        s=select(Mode::traffic_a_all,car,0,1,rd,0,0);assert(s.body==0&&s.tire==2);
        mem[a+12]=sb;assert(tire_a_known(car,ride,rd)==1);assert(choose().tire==(enabled?1u:2u));
        mem[a+12]=sa;mem[a+8]=fixture+100;assert(tire_a_known(car,ride,rd)==1);
        mem[a+8]=fixture;mem[b+12]=sc;assert(tire_a_known(car,ride,rd)==2);assert(choose().tire==2);
        mem[b+12]=sb;mem[b+8]=fixture+100;assert(tire_a_known(car,ride,rd)==2);
        mem[b+8]=fixture+1;mem[car+0x48c4+20*85]=0;assert(tire_a_known(car,ride,rd)==2);
        mem[car+0x48c4+20*85]=b;mem[ride+0x2c]=1;assert(tire_a_known(car,ride,rd)==2);
        mem[ride+0x2c]=3;mem[ride+16]=1;assert(tire_a_known(car,ride,rd)==2);
        mem[ride+16]=0;mem[ride+0x478]=3;assert(tire_a_known(car,ride,rd)==2);
        mem[ride+0x478]=4;assert(tire_a_known(car,ride,rd)==0);
        assert(tire_a_known(car,0,rd)==2&&tire_a_known(0,ride,rd)==2);
    }
}
