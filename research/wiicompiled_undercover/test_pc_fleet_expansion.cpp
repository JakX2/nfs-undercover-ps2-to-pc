#include "pc_fleet_expansion.h"
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <initializer_list>
using namespace uc_car_lod;
struct Slot { uint32_t hash=0; unsigned state=0; uint32_t solid=0; };
int main() {
    Slot models[90][3]{};
    uint32_t tags[90][3]{};
    auto slot=[&](unsigned i,unsigned l){assert(i<90&&l<3);return models[i][l];};
    auto flags=[&](unsigned i,unsigned l){assert(i<90&&l<3);return tags[i][l];};
    unsigned targets=0,ai=0;
    for(uint32_t type=0;type<100;++type) {
        const bool ok=type==49||type==52||type==60;
        const uint32_t base=extra_traffic_body_hash(type);
        assert(bool(base)==ok);
        const bool opponent=type==3||type==13||type==31||type==37;
        assert(extra_ai_b_type(type)==opponent);ai+=opponent;
        if(!ok) {
            auto unexpected=[](unsigned,unsigned)->Slot{assert(false);return {};};
            assert(extra_traffic_body(type,2,2,0,~0u,~0u,unexpected,flags)==2);
            continue;
        }
        ++targets;
        for(unsigned i:{0u,23u,28u,84u,85u}) for(unsigned l=0;l<3;++l)
            models[i][l]={i==23?base+l:1000+i*4+l,3,0x80000000u+i*32+l*4};
        auto choose=[&](uint32_t b=2,uint32_t t=2,uint32_t bucket=0,uint32_t fb=~0u,uint32_t ft=~0u){return extra_traffic_body(type,b,t,bucket,fb,ft,slot,flags);};
        for(unsigned b=0;b<=5;++b)for(unsigned t=0;t<=5;++t)for(unsigned bucket=0;bucket<4;++bucket)
            for(unsigned forced=0;forced<4;++forced) {
                const bool promote=b==2&&t>=2&&t<=4&&bucket==0&&forced==0;
                assert(choose(b,t,bucket,forced&1?2:~0u,forced&2?2:~0u)==(promote?0:b));
            }
        assert(choose(0xffffffffu,2)==0xffffffffu);
        for(unsigned i:{0u,23u,28u,84u,85u}) {
            auto saved=models[i][0];models[i][0]={};assert(choose()==1);models[i][0]=saved;
            saved=models[i][1];models[i][1]={};assert(choose()==2);models[i][1]=saved;
            tags[i][0]=1;assert(choose()==1);tags[i][0]=0;
            tags[i][1]=1;assert(choose()==2);tags[i][1]=0;
            tags[i][0]=2;assert(choose()==0);tags[i][0]=0;
            for(unsigned state:{1u,2u,4u}) {
                models[i][0].state=state;assert(choose()==1);models[i][0].state=3;
                models[i][1].state=state;assert(choose()==2);models[i][1].state=3;
                models[i][2].state=state;assert(choose()==2);models[i][2].state=3;
            }
        }
        auto saved=models[23][0];models[23][0].hash^=4;assert(choose()==1);models[23][0]=saved;
        models[23][0].solid=models[23][1].solid;assert(choose()==1);models[23][0]=saved;
        saved=models[23][1];models[23][1].hash^=4;assert(choose()==2);models[23][1]=saved;
        models[23][1].solid=models[23][2].solid;assert(choose()==2);models[23][1]=saved;
        tags[23][2]=1;assert(choose()==2);tags[23][2]=0;
        saved=models[85][2];models[85][2]={};assert(choose()==2);models[85][2]=saved;
        assert(!extra_traffic_covers(2,1,slot,flags));
        assert(!extra_traffic_covers(0,3,slot,flags));
        assert(choose()==0);
    }
    assert(targets==3&&ai==4);
    std::puts("UC_FLEET_EXPANSION_TEST traffic=3 extra_ai=4 selection_cases=1728 passed=1");
}
