#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    assert(mode()==Mode::traffic_a_all);
    constexpr uint32_t ride=0x80010000, info=0x80020000, car=0x80030000;
    constexpr uint32_t a=0x80040000, b=0x80041000, c=0x80042000, solid=0x80050000;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned writes=0;
    auto rd=[&](uint32_t x){assert(ram(x,4)); return mem[x];};
    auto wr=[&](uint32_t x,uint32_t v){assert(ram(x,4)); ++writes; mem[x]=v;};
    for (uint32_t id=0;id<100;++id) {
        const bool eligible=id==47||id==48||id==50||id==51||id==62||id==63;
        for (Mode m : {Mode::original,Mode::trace,Mode::player_a,Mode::traffic_b,Mode::traffic_a,Mode::traffic_a_all}) {
            for (uint32_t usage : {0u,2u,3u,4u}) for (uint32_t category : {0u,1u,2u}) {
                mem.clear(); writes=0;
                mem[ride]=id; mem[ride+0x478]=usage; mem[info+0x94]=category;
                mem[ride+8]=mem[ride+16]=2; mem[ride+12]=mem[ride+20]=4;
                bool change=eligible&&usage==4&&category==2&&(m==Mode::traffic_b||m==Mode::traffic_a||m==Mode::traffic_a_all);
                uint32_t min=change?((m==Mode::traffic_a_all||(m==Mode::traffic_a&&id==48))?0u:1u):2u;
                assert(expand(m,ride,info,rd,wr)==change);
                assert(writes==(change?2u:0u)&&traffic_range(ranges(ride,rd),min));
                assert(!expand(m,ride,info,rd,wr));
            }
        }
        if (!eligible) continue;
        mem.clear(); mem[ride]=id; mem[ride+0x478]=4; mem[info+0x94]=2;
        mem[ride+8]=mem[ride+16]=2; mem[ride+12]=mem[ride+20]=4;
        assert(expand(Mode::traffic_a_all,ride,info,rd,wr));
        mem[car+0x3f0]=ride; mem[car+0x6ccc]=0; mem[car+0x6cd0]=4;
        assert(widened_traffic(Mode::traffic_a_all,car,rd));
        mem[car+0x48c0]=a; mem[car+0x48c4]=b; mem[car+0x48c8]=c;
        mem[a+8]=10; mem[b+8]=11; mem[c+8]=12;
        mem[a+12]=mem[b+12]=mem[c+12]=solid;
        auto choose=[&](uint32_t bucket,uint32_t forced=0xffffffffu){return select(Mode::traffic_a_all,car,bucket,bucket,rd,bucket,bucket,forced,forced);};
        auto s=choose(0); assert(s.body==0&&s.tire==2);
        for (uint32_t bucket=1;bucket<=4;++bucket) {s=choose(bucket); assert(s.body==(bucket==1?3u:4u)&&s.tire==s.body);}
        s=choose(0,0); assert(s.body==2&&s.tire==2);
        mem[a+8]=11; assert(choose(0).body==1);
        mem[a+8]=12; assert(choose(0).body==1);
        mem[a+8]=10; mem[a+12]=0; assert(choose(0).body==1);
        mem[a+12]=solid; mem[car+0x48c0]=0; assert(choose(0).body==1);
        mem[car+0x48c0]=a; mem[b+12]=0; assert(choose(0).body==2);
        mem[b+12]=solid; assert(choose(0).body==0);
        mem[ride+16]=1; assert(!widened_traffic(Mode::traffic_a_all,car,rd));
    }
}
