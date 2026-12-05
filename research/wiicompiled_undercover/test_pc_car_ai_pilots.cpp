#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,car=0x80030000,info=0x80020000,a=0x80042000,b=0x80040000,c=0x80041000,sa=0x80052000,sb=0x80050000,sc=0x80051000;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned writes=0,eligible=0;
    auto rd=[&](uint32_t x){assert(ram(x,4));auto it=mem.find(x);return it==mem.end()?0u:it->second;};
    auto wr=[&](uint32_t x,uint32_t v){assert(x==ride+8);++writes;mem[x]=v;};
    const char* flag=std::getenv("UC_PC_CAR_LOD");
    assert((mode()==Mode::ai_a_pilot)==(flag&&std::strcmp(flag,"ai-a-pilot")==0));
    assert((mode()==Mode::police_b_pilot)==(flag&&std::strcmp(flag,"police-b-pilot")==0));
    mem[car+0x3f0]=ride;
    for(auto m:{Mode::ai_a_pilot,Mode::police_b_pilot}) {
        const bool police=m==Mode::police_b_pilot;
        const uint32_t type=police?72:18, usage=police?3:2, cls=police?1:0, min=police?1:0, max=police?3:4;
        for(uint32_t t=0;t<100;++t) for(uint32_t u=0;u<8;++u) for(uint32_t k=0;k<3;++k) for(uint32_t x:{3u,4u}) {
            mem[ride]=t;mem[ride+0x478]=u;mem[info+0x94]=k;mem[ride+8]=2;mem[ride+12]=x;mem[ride+16]=1;mem[ride+20]=x;writes=0;
            const bool ok=t==type&&u==usage&&k==cls&&x==max;
            assert(expand(m,ride,info,rd,wr)==ok);assert(writes==unsigned(ok));
            assert(mem[ride+8]==(ok?min:2u)&&mem[ride+16]==1&&mem[ride+12]==x&&mem[ride+20]==x);
            assert(!expand(m,ride,info,rd,wr));assert(writes==unsigned(ok));eligible+=ok;
        }
        mem[ride]=type;mem[ride+0x478]=usage;mem[info+0x94]=cls;mem[ride+8]=min;mem[ride+12]=max;mem[ride+16]=1;mem[ride+20]=max;
        mem[car+0x6ccc]=min;mem[car+0x6cd0]=max;
        assert(render_min(m,car,rd)==2);
        assert(render_min(Mode::original,car,rd)==min);
        assert(render_min(police?Mode::ai_a_pilot:Mode::police_b_pilot,car,rd)==min);
        mem[a+8]=100;mem[b+8]=101;mem[c+8]=102;mem[a+12]=sa;mem[b+12]=sb;mem[c+12]=sc;
        for(unsigned slot:{0u,23u,84u,85u}) {mem[car+0x48c0+20*slot]=police?0:a|1;mem[car+0x48c4+20*slot]=b|1;mem[car+0x48c8+20*slot]=c|2;}
        auto choose=[&](uint32_t body=2,uint32_t tire=2,uint32_t bucket=0,uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu){return select(m,car,body,tire,rd,bucket,bucket,fb,ft);};
        const auto before=mem;auto s=choose();assert(s.body==min&&s.tire==2&&mem==before);
        for(uint32_t n=3;n<=max;++n) {s=choose(n,n,n-2);assert(s.body==n&&s.tire==n);s=choose(2,n);assert(s.body==min&&s.tire==n);}
        assert(choose(2,2,1).body==2&&choose(2,2,0,2).body==2&&choose(2,2,0,0xffffffffu,2).body==2);
        assert(choose(2,1).body==2&&choose(0xffffffffu,2).body==0xffffffffu);
        if(police) assert(choose(2,4).body==2);
        if(!police) {
            mem[car+0x48c0+20*23]=0;assert(choose().body==1);mem[car+0x48c0+20*23]=a;
            mem[a+12]=sb;assert(choose().body==1);mem[a+12]=sa;
            mem[a+8]=102;assert(choose().body==1);mem[a+8]=100;
            mem[car+0x48c0+20*84]=0x1234;assert(choose().body==1);mem[car+0x48c0+20*84]=a;
        }
        mem[car+0x48c4+20*23]=0;assert(choose().body==2);mem[car+0x48c4+20*23]=b;
        mem[car+0x48c8+20*85]=0;assert(choose().body==2);mem[car+0x48c8+20*85]=c;
        mem[b+12]=sc;assert(choose().body==2);mem[b+12]=sb;
        mem[ride+16]=0;assert(render_min(m,car,rd)==min&&choose().body==2);mem[ride+16]=1;
        mem[car+0x6cd0]=max==3?4:3;assert(render_min(m,car,rd)==min&&choose().body==2);mem[car+0x6cd0]=max;
        mem[ride+0x478]=4;assert(render_min(m,car,rd)==min&&choose().body==2);
    }
    assert(eligible==2);
    std::puts("UC_AI_PILOTS_TEST eligibility=9600 eligible=2 passed=1");
}
