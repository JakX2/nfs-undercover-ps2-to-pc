#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,info=0x80020000,car=0x80030000;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned writes=0,eligible=0;
    auto rd=[&](uint32_t x){assert(ram(x,4));auto it=mem.find(x);return it==mem.end()?0u:it->second;};
    auto wr=[&](uint32_t x,uint32_t v){assert(x==ride+8||x==ride+16);++writes;mem[x]=v;};
    auto traffic=[](uint32_t t){return t==49||t==52||t==60;};
    auto prior=[](uint32_t t){return t==4||t==9||t==18||t==22||t==26||t==30;};
    auto extra=[](uint32_t t){return t==3||t==13||t==31||t==37;};
    const char* flag=std::getenv("UC_PC_CAR_LOD");
    const char* high=std::getenv("UC_TEST_HIGH");
    uc_pc_settings.vehicle_detail_high=high&&std::strcmp(high,"1")==0;
    assert(mode()==(flag&&std::strcmp(flag,"traffic-a-extra")==0?Mode::traffic_a_extra:
        flag&&std::strcmp(flag,"ai-b-expanded")==0?Mode::ai_b_expanded:
        !flag&&uc_pc_settings.vehicle_detail_high?Mode::traffic_a_all:Mode::original));
    for(auto m:{Mode::traffic_a_extra,Mode::ai_b_expanded,Mode::original,Mode::traffic_a_all,Mode::ai_b_known}) {
        for(uint32_t t=0;t<100;++t)for(uint32_t u=0;u<8;++u)for(uint32_t k=0;k<3;++k)for(uint32_t alt:{1u,2u}) {
            mem.clear();mem[ride]=t;mem[ride+0x478]=u;mem[info+0x94]=k;
            mem[ride+8]=2;mem[ride+12]=4;mem[ride+16]=alt;mem[ride+20]=4;writes=0;
            const bool tr=u==4&&k==2&&alt==2&&((m==Mode::traffic_a_extra&&traffic(t))||
                (m==Mode::traffic_a_all&&(t==47||t==48||t==50||t==51||t==62||t==63)));
            const bool ai=u==2&&k==0&&alt==1&&((m==Mode::ai_b_expanded&&(prior(t)||extra(t)))||(m==Mode::ai_b_known&&prior(t)));
            assert(expand(m,ride,info,rd,wr)==(tr||ai));
            assert(writes==(tr?2u:ai?1u:0u));
            assert(mem[ride+8]==(tr?0u:ai?1u:2u)&&mem[ride+16]==(tr?0u:alt));
            assert(mem[ride+12]==4&&mem[ride+20]==4);
            assert(!expand(m,ride,info,rd,wr)&&writes==(tr?2u:ai?1u:0u));
            eligible+=tr||ai;
        }
    }
    assert(eligible==25);
    for(uint32_t t=0;t<100;++t)for(auto m:{Mode::traffic_a_extra,Mode::ai_b_expanded}) {
        const bool tr=m==Mode::traffic_a_extra;
        const bool ok=tr?traffic(t):prior(t)||extra(t);
        const uint32_t min=tr?0:1,usage=tr?4:2;
        mem.clear();mem[ride]=t;mem[ride+0x478]=usage;mem[ride+8]=min;mem[ride+12]=4;
        mem[ride+16]=min;mem[ride+20]=4;mem[ride+0x2c]=3;
        mem[car+0x3f0]=ride;mem[car+0x6ccc]=min;mem[car+0x6cd0]=4;
        for(unsigned i:{0u,23u,28u,84u,85u})for(unsigned l=0;l<3;++l) {
            uint32_t model=0x80040000u+64*i+16*l;
            mem[car+0x48c0+20*i+4*l]=model;
            mem[model+8]=(tr&&i==23?extra_traffic_body_hash(t):1000u+4*i)+l;
            mem[model+12]=0x80050000u+64*i+16*l;
        }
        assert(render_min(m,car,rd)==(ok?2u:min));
        auto choose=[&](uint32_t b=2,uint32_t ti=2,uint32_t bucket=0,uint32_t fb=~0u,uint32_t ft=~0u){return select(m,car,b,ti,rd,bucket,bucket,fb,ft);};
        const auto snapshot=mem;
        auto s=choose();assert(s.body==(ok?min:2u)&&s.tire==2&&mem==snapshot);
        for(uint32_t n:{3u,4u}) {s=choose(n,n,n-2);assert(s.body==n&&s.tire==n);s=choose(2,n);assert(s.body==(ok?min:2u)&&s.tire==n);}
        assert(choose(2,2,1).body==2&&choose(2,2,0,2).body==2&&choose(2,2,0,~0u,2).body==2);
        if(ok) {
            const auto body_addr=car+0x48c0+20*23;
            if(tr) {mem[body_addr]|=1;assert(choose().body==1);mem[body_addr]&=~1u;}
            if(tr||extra(t)) {mem[body_addr+4]|=1;assert(choose().body==2);mem[body_addr+4]&=~1u;}
            auto old=mem[body_addr+4];mem[body_addr+4]=0;assert(choose().body==2);mem[body_addr+4]=old;
            mem[ride+16]=2;assert(render_min(m,car,rd)==min&&choose().body==2);mem[ride+16]=min;
            mem[car+0x6cd0]=3;assert(render_min(m,car,rd)==min&&choose().body==2);mem[car+0x6cd0]=4;
            mem[ride+0x478]=0;assert(render_min(m,car,rd)==min&&choose().body==2);
        }
    }
    std::puts("UC_FLEET_INTEGRATION_TEST eligibility=24000 eligible=25 render_configs=200 passed=1");
}
