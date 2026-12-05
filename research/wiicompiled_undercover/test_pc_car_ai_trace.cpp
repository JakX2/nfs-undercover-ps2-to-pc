#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000,car=0x80030000,model=0x80040000,solid=0x80050000;
    std::unordered_map<uint32_t,uint32_t> mem;
    auto rd=[&](uint32_t x){assert(ram(x,4));auto it=mem.find(x);return it==mem.end()?0u:it->second;};
    const char* flag=std::getenv("UC_PC_CAR_AI_TRACE");
    assert(ai_trace_enabled()==(flag&&std::strcmp(flag,"1")==0));
    AiTraceState state;
    unsigned emitted=0;
    auto collect=[&](const AiSample& s){
        ++emitted;assert(s.type==9 && s.usage>=1&&s.usage<=3);
        assert(s.cap==3&&s.range.primary_min==2&&s.range.primary_max==4&&s.range.alt_min==1&&s.range.alt_max==4);
        assert(s.models.valid&&s.models.bound[0]==0&&s.models.bound[1]==2&&s.models.bound[2]==0);
        for(const auto& w:s.wheels)assert(w[0].state==0&&w[1].state==3&&w[1].hash==123&&w[2].state==0);
    };
    mem[car+0x3f0]=ride;mem[ride]=9;mem[ride+8]=2;mem[ride+12]=4;mem[ride+16]=1;mem[ride+20]=4;mem[ride+0x2c]=3;
    mem[model+8]=123;mem[model+12]=solid;
    for(unsigned wheel:{84u,85u})mem[car+0x48c4+20*wheel]=model|1;
    for(uint32_t use=0;use<8;++use) {
        mem[ride+0x478]=use;
        const auto snapshot=mem;
        assert(sample_ai(state,car,2,2,rd,collect)==(use>=1&&use<=3));
        assert(!sample_ai(state,car,2,2,rd,collect));
        assert(mem==snapshot);
    }
    assert(emitted==3);mem[ride+0x478]=2;
    assert(sample_ai(state,car,3,2,rd,collect));assert(sample_ai(state,car,3,3,rd,collect));
    assert(emitted==5);
    assert(!sample_ai(state,car,0xffffffffu,0,rd,collect));
    assert(!sample_ai(state,car,0,5,rd,collect));
    assert(!sample_ai(state,0,0,0,rd,collect));
    mem[ride]=0xffffffffu;assert(!sample_ai(state,car,0,0,rd,collect));
    mem[ride]=9;mem[car+0x3f0]=0;assert(!sample_ai(state,car,0,0,rd,collect));
    mem[car+0x3f0]=ride;
    AiTraceState capacity;unsigned count=0;
    for(uint32_t id=0;id<256;++id){mem[ride]=id;sample_ai(capacity,car,2,2,rd,[&](const AiSample&){++count;});}
    assert(count==128);
}
