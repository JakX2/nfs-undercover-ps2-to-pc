#include "pc_eatrax_unified.h"
#include <cassert>
#include <limits>
using namespace uc_eatrax_unified;
int main() {
    // Exhaustively check the first five entries (4^5 combinations), including
    // both-bank state 3 and disabled state 0.
    for(unsigned code=0;code<1024;++code) {
        States s{}; unsigned n=code;
        uint32_t a=0,b=0,common=0;
        for(unsigned i=0;i<5;++i) {
            s[i]=uint8_t(n%4);n/=4;
            if(s[i]==1 || s[i]==3) a|=1u<<i;
            if(s[i]==2 || s[i]==3) b|=1u<<i;
            if(s[i]!=0) common|=1u<<i;
        }
        auto d=decide(1,s,a,b,count(a),count(b));
        assert(d.mask==common);
        assert(d.result==((a==common && b==common)?Result::unchanged:Result::applied));
        assert(decide(0,s,a,b,count(a),count(b)).result==Result::gated);
        assert(decide(1,s,a^32u,b,count(a^32u),count(b)).result==Result::mismatch);
    }
    States s{};s.fill(3);assert(decide(1,s,0x3fffffffu,0x3fffffffu,30,30).result==Result::unchanged);
    s.fill(3);assert(decide(1,s,0,0,0,0).result==Result::mismatch);
    s[29]=0;assert(decide(1,s,0x1fffffffu,0x1fffffffu,29,29).mask==0x1fffffffu);
    s[29]=4;assert(decide(1,s,0,0,0,0).result==Result::invalid);
    s[29]=5;assert(decide(1,s,0,0,0,0).result==Result::invalid);
    s={};s[0]=1;s[1]=2;s[2]=0;s[29]=3;
    std::array<uint32_t,12> guest{};
    const uint32_t a=0x20000001u,b=0x20000002u;
    guest[0]=a;guest[6]=b;guest[2]=guest[8]=2;
    guest[1]=123;guest[7]=456;guest[3]=789;guest[9]=1011;
    const auto before=guest; unsigned reads=0,writes=0;
    auto read=[&](uint32_t addr){assert(addr>=base && addr<base+48 && !(addr&3));++reads;return guest.at((addr-base)/4);};
    auto write=[&](uint32_t addr,uint32_t v){assert(addr==base || addr==base+8 || addr==base+24 || addr==base+32);++writes;guest.at((addr-base)/4)=v;};
    assert(apply(base+4,1,s,a,b,read,write).result==Result::invalid);
    assert(apply(base,0,s,a,b,read,write).result==Result::gated);
    assert(reads==0 && writes==0 && guest==before);
    assert(apply(base,1,s,a^1,b,read,write).result==Result::mismatch);
    assert(writes==0 && guest==before);
    guest[2]=1;assert(apply(base,1,s,a,b,read,write).result==Result::mismatch);assert(writes==0);guest[2]=2;
    const auto d=apply(base,1,s,a,b,read,write);
    assert(d.result==Result::applied && d.mask==0x20000003u && writes==4);
    assert(guest[0]==d.mask && guest[6]==d.mask && guest[2]==3 && guest[8]==3);
    for(unsigned i:{1u,3u,4u,5u,7u,9u,10u,11u})assert(guest[i]==before[i]);
    std::puts("UC_EATRAX_UNIFIED_TEST passed 1024 combinations and guarded writes");
}
