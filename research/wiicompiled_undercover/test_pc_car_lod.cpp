#include "pc_car_lod.h"
#include <cassert>
#include <unordered_map>
using namespace uc_car_lod;
int main() {
    constexpr uint32_t ride=0x80010000, info=0x80020000, car=0x80030000;
    constexpr uint32_t model_a=0x80040000, model_b=0x80041000, solid=0x80050000;
    std::unordered_map<uint32_t,uint32_t> mem;
    unsigned writes=0,reads=0;
    auto rd=[&](uint32_t a){assert(ram(a,4)); ++reads; return mem[a];};
    auto wr=[&](uint32_t a,uint32_t v){assert(ram(a,4)); ++writes; mem[a]=v;};
    mem[ride]=7;
    for (auto off:{8u,12u,16u,20u}) mem[ride+off]=1;
    assert(!expand(Mode::original,ride,info,rd,wr)); assert(!reads&&!writes);
    assert(!expand(Mode::trace,ride,info,rd,wr)); assert(!writes);
    mem[ride+0x478]=2; assert(!expand(Mode::player_a,ride,info,rd,wr));
    mem[ride+0x478]=0; mem[info+0x94]=2; assert(!expand(Mode::player_a,ride,info,rd,wr));
    mem[info+0x94]=0; mem[ride+8]=2; assert(!expand(Mode::player_a,ride,info,rd,wr));
    mem[ride+8]=1; assert(!expand(Mode::player_a,ride,0,rd,wr));
    assert(!expand(Mode::player_a,0xffffffff,info,rd,wr));
    assert(!writes);
    assert(expand(Mode::player_a,ride,info,rd,wr)); assert(writes==2&&ab(ranges(ride,rd)));
    assert(!expand(Mode::player_a,ride,info,rd,wr)); assert(writes==2);
    mem[car+0x3f0]=ride; mem[car+0x6cd0]=1;
    mem[car+0x48c0]=model_a|1; mem[car+0x48c4]=model_b|2;
    mem[model_a+8]=1; mem[model_b+8]=2; mem[model_a+12]=solid; mem[model_b+12]=solid;
    auto choose=[&](uint32_t body,uint32_t tire){return select(Mode::player_a,car,body,tire,rd);};
    auto s=choose(0,0); assert(s.body==0&&s.tire==1);
    s=choose(1,1); assert(s.body==1&&s.tire==1);
    mem[model_a+12]=0; s=choose(0,0); assert(s.body==1&&s.tire==1);
    mem[model_a+12]=solid; mem[model_a+8]=2; assert(choose(0,1).body==1);
    mem[model_a+8]=1; mem[car+0x48c0+20+4]=model_b; assert(choose(0,1).body==1);
    mem[car+0x48c0+20]=0xfffffffc; assert(choose(0,1).body==1);
    mem[car+0x48c0+20]=model_a; assert(choose(0,1).body==0);
    mem[model_b+12]=0; assert(choose(0,1).body==1); mem[model_b+12]=solid;
    mem[ride+0x478]=4;
    constexpr uint32_t model_c=0x80042000;
    mem[car+0x48c8]=model_c; mem[model_c+12]=solid;
    auto traffic=traffic_models(car,rd);
    assert(traffic.valid && traffic.bound[0]==2 && traffic.bound[1]==2 && traffic.bound[2]==1);
    s=select(Mode::trace,car,2,3,rd); assert(s.body==2&&s.tire==3);
    const unsigned before=reads;
    s=select(Mode::trace,car,2,3,rd); assert(s.body==2&&s.tire==3&&reads-before<10);
    s=choose(0,0); assert(s.body==0&&s.tire==0);
    mem[car+0x48c8]=0xfffffffc;
    traffic=traffic_models(car,rd); assert(!traffic.valid && !traffic.bound[2]);
    s=select(Mode::original,0xffffffff,0,0,rd); assert(s.body==0&&s.tire==0);
    assert(writes==2);
    // Traffic experiment: six observed IDs only, exact original class/range.
    mem.clear(); mem[ride]=48; mem[ride+0x478]=4; mem[info+0x94]=2;
    mem[ride+8]=mem[ride+16]=2; mem[ride+12]=mem[ride+20]=4;
    assert(!expand(Mode::trace,ride,info,rd,wr));
    assert(!expand(Mode::player_a,ride,info,rd,wr));
    mem[ride]=49; assert(!expand(Mode::traffic_b,ride,info,rd,wr));
    mem[ride]=48; mem[info+0x94]=1; assert(!expand(Mode::traffic_b,ride,info,rd,wr));
    mem[info+0x94]=2; mem[ride+16]=1; assert(!expand(Mode::traffic_b,ride,info,rd,wr));
    mem[ride+16]=2; assert(writes==2);
    assert(expand(Mode::traffic_b,ride,info,rd,wr));
    assert(writes==4 && traffic_range(ranges(ride,rd),1));
    assert(!expand(Mode::traffic_b,ride,info,rd,wr));
    mem[car+0x3f0]=ride; mem[car+0x6ccc]=1; mem[car+0x6cd0]=4;
    assert(widened_traffic(Mode::traffic_b,car,rd));
    assert(!widened_traffic(Mode::trace,car,rd));
    mem[car+0x48c4]=model_b|1; mem[car+0x48c8]=model_c;
    mem[model_b+8]=11; mem[model_c+8]=12;
    mem[model_b+12]=mem[model_c+12]=solid;
    auto choose_b=[&](uint32_t body,uint32_t tire,uint32_t bucket,uint32_t tb,
                      uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu){
        return select(Mode::traffic_b,car,body,tire,rd,bucket,tb,fb,ft);
    };
    s=choose_b(1,1,0,0); assert(s.body==1&&s.tire==2);
    s=choose_b(2,2,1,1); assert(s.body==3&&s.tire==3);
    s=choose_b(3,3,2,2); assert(s.body==4&&s.tire==4);
    s=choose_b(4,4,50,50); assert(s.body==4&&s.tire==4);
    s=choose_b(1,1,0,0,1,1); assert(s.body==2&&s.tire==2);
    s=choose_b(4,4,0,0,4,4); assert(s.body==4&&s.tire==4);
    s=choose_b(0xffffffffu,0xffffffffu,0,0); assert(s.body==0xffffffffu&&s.tire==0xffffffffu);
    mem[model_b+12]=0; s=choose_b(1,1,0,0); assert(s.body==2&&s.tire==2);
    mem[model_b+12]=solid; mem[model_b+8]=12; assert(choose_b(1,1,0,0).body==2);
    mem[model_b+8]=11; mem[car+0x48c8+20]=model_c; assert(choose_b(1,1,0,0).body==2);
    mem[car+0x48c4+20]=model_b; assert(choose_b(1,1,0,0).body==1);
    mem[car+0x48c4+40]=0xfffffffc; assert(choose_b(1,1,0,0).body==2);
    mem[car+0x48c4+40]=0; mem[ride]=49;
    assert(!widened_traffic(Mode::traffic_b,car,rd));
    s=choose_b(2,2,1,1); assert(s.body==2&&s.tire==2);
    assert(writes==4);
    // A pilot: type 48 only; other confirmed types keep B.
    for (uint32_t id : {47u,48u,49u,50u,51u,62u,63u,72u}) {
        mem[ride]=id; mem[ride+8]=mem[ride+16]=2;
        assert(expand(Mode::traffic_a,ride,info,rd,wr)==traffic_type(id));
        assert(traffic_range(ranges(ride,rd),traffic_type(id)?(id==48?0u:1u):2u));
    }
    mem[ride]=48; mem[ride+8]=mem[ride+16]=2;
    mem[info+0x94]=1; assert(!expand(Mode::traffic_a,ride,info,rd,wr));
    mem[info+0x94]=2; mem[ride+0x478]=3; assert(!expand(Mode::traffic_a,ride,info,rd,wr));
    mem[ride+0x478]=4; assert(expand(Mode::traffic_a,ride,info,rd,wr));
    mem[car+0x6ccc]=0;
    assert(widened_traffic(Mode::traffic_a,car,rd));
    assert(!widened_traffic(Mode::traffic_b,car,rd));
    assert(!widened_traffic(Mode::trace,car,rd));
    mem[car+0x48c0]=mem[car+0x48c0+20]=model_a;
    mem[model_a+8]=10; mem[model_a+12]=solid;
    auto choose_a=[&](uint32_t body,uint32_t tire,uint32_t bucket,uint32_t tb,
                      uint32_t fb=0xffffffffu,uint32_t ft=0xffffffffu){
        return select(Mode::traffic_a,car,body,tire,rd,bucket,tb,fb,ft);
    };
    s=choose_a(0,0,0,0); assert(s.body==0&&s.tire==2);
    for (uint32_t bucket=1;bucket<=4;++bucket) {
        s=choose_a(bucket,bucket,bucket,bucket);
        assert(s.body==original_traffic_lod(bucket,0xffffffffu)&&s.tire==s.body);
    }
    s=choose_a(0,0,0,0,0,0); assert(s.body==2&&s.tire==2);
    s=choose_a(0,4,0,0,0xffffffffu,4); assert(s.body==0&&s.tire==4);
    s=choose_a(0xffffffffu,0xffffffffu,0,0); assert(s.body==0xffffffffu&&s.tire==0xffffffffu);
    mem[car+0x48c0+20]=0; assert(choose_a(0,0,0,0).body==1);
    mem[car+0x48c0+20]=model_a;
    mem[model_a+8]=11; assert(choose_a(0,0,0,0).body==1);
    mem[model_a+8]=12; assert(choose_a(0,0,0,0).body==1);
    mem[model_a+8]=10; mem[model_a+12]=0; assert(choose_a(0,0,0,0).body==1);
    mem[model_a+12]=solid; mem[car+0x48c0]=0xfffffffc; assert(choose_a(0,0,0,0).body==1);
    mem[car+0x48c0]=model_a; mem[model_b+12]=0; assert(choose_a(0,0,0,0).body==2);
    mem[model_b+12]=solid; assert(choose_a(0,0,0,0).body==0);
    mem[ride]=47; mem[ride+8]=mem[ride+16]=1; mem[car+0x6ccc]=1;
    assert(widened_traffic(Mode::traffic_a,car,rd));
    s=choose_a(1,1,0,0); assert(s.body==1&&s.tire==2);
}
