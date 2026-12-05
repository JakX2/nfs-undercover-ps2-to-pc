#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,car=0x80030000,info=0x80020000,b=0x80040000,c=0x80041000,sb=0x80050000,sc=0x80051000;
    constexpr auto known=Mode::ai_b_known;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned writes=0,eligible=0;
    auto rd=[&](uint32_t x){assert(ram(x,4));auto it=mem.find(x);return it==mem.end()?0u:it->second;};
    auto wr=[&](uint32_t x,uint32_t v){assert(x==ride+8);++writes;mem[x]=v;};
    const char* flag=std::getenv("UC_PC_CAR_LOD");
    assert((mode()==known)==(flag&&std::strcmp(flag,"ai-b-known")==0));
    auto expected=[](uint32_t t){return t==4||t==9||t==18||t==22||t==26||t==30;};
    mem[ride+12]=4;mem[ride+16]=1;mem[ride+20]=4;
    mem[car+0x3f0]=ride;mem[car+0x6ccc]=1;mem[car+0x6cd0]=4;
    for(uint32_t type=0;type<100;++type) for(uint32_t usage=0;usage<8;++usage) for(uint32_t cls=0;cls<3;++cls) {
        mem[ride]=type;mem[ride+0x478]=usage;mem[info+0x94]=cls;mem[ride+8]=2;writes=0;
        const bool ok=expected(type)&&usage==2&&cls==0;
        assert(expand(known,ride,info,rd,wr)==ok);assert(writes==unsigned(ok));
        assert(mem[ride+8]==(ok?1u:2u)&&mem[ride+16]==1&&mem[ride+12]==4&&mem[ride+20]==4);
        assert(!expand(known,ride,info,rd,wr));assert(writes==unsigned(ok));eligible+=ok;
    }
    assert(eligible==6);
    mem[ride+0x478]=2;mem[info+0x94]=0;mem[ride+8]=1;
    mem[b+12]=sb;mem[c+12]=sc;
    for(unsigned slot:{0u,23u,84u,85u}) {mem[car+0x48c4+20*slot]=b|1;mem[car+0x48c8+20*slot]=c|2;}
    for(uint32_t type=0;type<100;++type) {
        mem[ride]=type;mem[b+8]=type*16+1;mem[c+8]=type*16+2;
        const bool ok=expected(type);const auto before=mem;
        assert(widened_ai_b(known,car,rd)==ok);
        assert(widened_ai_b(Mode::ai_b_pilot,car,rd)==(type==18));
        assert(render_min(known,car,rd)==(ok?2u:1u));
        for(auto m:{Mode::original,Mode::traffic_a_all,Mode::player_a}) {
            assert(render_min(m,car,rd)==1);
            auto s=select(m,car,2,2,rd);assert(s.body==2&&s.tire==2);
        }
        auto choose=[&](uint32_t body=2,uint32_t tire=2,uint32_t bucket=0,uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu){return select(known,car,body,tire,rd,bucket,bucket,fb,ft);};
        auto s=choose();assert(s.body==(ok?1u:2u)&&s.tire==2&&mem==before);
        for(unsigned n:{3u,4u}) {s=choose(n,n,n-2);assert(s.body==n&&s.tire==n);}
        assert(choose(2,2,1).body==2&&choose(2,2,0,2).body==2&&choose(2,2,0,0xffffffffu,2).body==2);
        if(ok) {
            mem[car+0x48c4+20*23]=0;assert(choose().body==2);mem[car+0x48c4+20*23]=b;
            mem[car+0x48c8+20*85]=0;assert(choose().body==2);mem[car+0x48c8+20*85]=c;
            mem[b+12]=sc;assert(choose().body==2);mem[b+12]=sb;
            mem[ride+16]=0;assert(!widened_ai_b(known,car,rd)&&choose().body==2);mem[ride+16]=1;
            // Same type with a different configured wheel/part hash set.
            mem[b+8]+=10000;mem[c+8]+=10000;assert(choose().body==1);
        }
    }
    assert(ai_b_select(0,0xffffffffu,2,2,0,0xffffffffu,0xffffffffu,rd).body==2);
    std::puts("UC_AI_B_KNOWN_TEST eligibility=2400 eligible=6 passed=1");
}
