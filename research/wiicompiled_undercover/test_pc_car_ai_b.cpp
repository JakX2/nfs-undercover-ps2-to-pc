#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,car=0x80030000,info=0x80020000,b=0x80040000,c=0x80041000,sb=0x80050000,sc=0x80051000;
    constexpr auto pilot=Mode::ai_b_pilot;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned writes=0;
    auto rd=[&](uint32_t x){assert(ram(x,4));auto it=mem.find(x);return it==mem.end()?0u:it->second;};
    auto wr=[&](uint32_t x,uint32_t v){assert(x==ride+8);++writes;mem[x]=v;};
    const char* flag=std::getenv("UC_PC_CAR_LOD");
    assert((mode()==pilot)==(flag&&std::strcmp(flag,"ai-b-pilot")==0));
    mem[ride]=18;mem[ride+0x478]=2;mem[info+0x94]=0;mem[ride+8]=2;mem[ride+12]=4;mem[ride+16]=1;mem[ride+20]=4;
    mem[car+0x3f0]=ride;mem[car+0x6ccc]=2;mem[car+0x6cd0]=4;
    for(uint32_t type=0;type<100;++type) for(uint32_t usage=0;usage<8;++usage) for(uint32_t cls=0;cls<3;++cls) {
        mem[ride]=type;mem[ride+0x478]=usage;mem[info+0x94]=cls;mem[ride+8]=2;writes=0;
        const bool ok=type==18&&usage==2&&cls==0;
        assert(expand(pilot,ride,info,rd,wr)==ok);assert(writes==unsigned(ok));
        assert(mem[ride+8]==(ok?1u:2u)&&mem[ride+16]==1&&mem[ride+12]==4&&mem[ride+20]==4);
    }
    mem[ride]=18;mem[ride+0x478]=2;mem[info+0x94]=0;mem[ride+8]=2;writes=0;
    assert(!expand(Mode::original,ride,info,rd,wr));
    assert(expand(pilot,ride,info,rd,wr));assert(!expand(pilot,ride,info,rd,wr));assert(writes==1);
    mem[car+0x6ccc]=1;assert(widened_ai_b(pilot,car,rd));assert(render_min(pilot,car,rd)==2);
    assert(render_min(Mode::traffic_a_all,car,rd)==1);
    mem[b+8]=123;mem[c+8]=124;mem[b+12]=sb;mem[c+12]=sc;
    for(unsigned slot:{0u,23u,84u,85u}) {mem[car+0x48c4+20*slot]=b|1;mem[car+0x48c8+20*slot]=c|2;}
    auto choose=[&](uint32_t body=2,uint32_t tire=2,uint32_t bucket=0,uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu){return select(pilot,car,body,tire,rd,bucket,bucket,fb,ft);};
    auto before=mem;auto s=choose();assert(s.body==1&&s.tire==2&&mem==before);
    for(unsigned n:{3u,4u}) {s=choose(n,n,n-2);assert(s.body==n&&s.tire==n);s=choose(2,n);assert(s.body==1&&s.tire==n);}
    assert(choose(2,2,1).body==2&&choose(2,2,0,2).body==2&&choose(2,2,0,0xffffffffu,2).body==2);
    assert(choose(2,1).body==2&&choose(0xffffffffu,2).body==0xffffffffu);
    mem[b+8]=124;assert(choose().body==2);mem[b+8]=123;mem[b+12]=sc;assert(choose().body==2);mem[b+12]=sb;
    mem[car+0x48c4+20*23]=0;assert(choose().body==2);mem[car+0x48c4+20*23]=b;
    mem[car+0x48c8+20*85]=0;assert(choose().body==2);mem[car+0x48c8+20*85]=c;
    mem[car+0x48c4+20*85]=0x1234;assert(choose().body==2);mem[car+0x48c4+20*85]=b;
    mem[ride+16]=0;assert(!widened_ai_b(pilot,car,rd)&&render_min(pilot,car,rd)==1&&choose().body==2);mem[ride+16]=1;
    mem[ride]=72;assert(choose().body==2);mem[ride]=18;mem[ride+0x478]=3;assert(choose().body==2);
    assert(!widened_ai_b(pilot,0,rd));
}
