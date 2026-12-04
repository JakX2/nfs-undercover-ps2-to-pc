#include "pc_control_text.h"
#include <cassert>
#include <unordered_map>
#include <string>
int main() {
    constexpr uint32_t obj=0x81000000u, out=0x81001000u;
    std::unordered_map<uint32_t,uint32_t> mem;
    std::unordered_map<uint32_t,uint16_t> writes;
    auto read=[&](uint32_t a){return mem[a];};
    auto write=[&](uint32_t a,uint16_t v){writes[a]=v;};
    auto run=[&]{writes.clear();return uc_pc_control_text_apply(obj,out,read,write);};
    auto result=[&]{std::string s;for(uint32_t a=out;writes.at(a);a+=2)s+=char(writes.at(a));return s;};
    mem[0x8070ba9cu]=1;mem[obj+24]=2;
    mem[obj+16]=0xef3ef121u;mem[obj+100]=0xd8af6485u;
    assert(run()&&result()=="Accept"&&writes.size()==7);
    mem[obj+16]=0xef3ef122u;mem[obj+100]=0xc1c92f0fu;
    assert(run()&&result()=="Back"&&writes.size()==5);
    mem[obj+100]=0xd8af6485u;assert(!run()&&writes.empty());
    mem[obj+100]=0xc1c92f0fu;mem[obj+16]=0xef3ef12cu;assert(!run()&&writes.empty());
    mem[obj+16]=0xef3ef122u;mem[obj+24]=3;assert(!run()&&writes.empty());
    mem[obj+24]=2;mem[0x8070ba9cu]=0;assert(!run()&&writes.empty());
    mem[0x8070ba9cu]=1;
    assert(!uc_pc_control_text_apply(obj,0x817ffffeu,read,write)&&writes.empty());
    assert(!uc_pc_control_text_apply(0x817ffffcu,out,read,write)&&writes.empty());
    assert(!uc_pc_control_text_apply(0xdeadbeefu,out,read,write)&&writes.empty());
    assert(!uc_pc_control_text_apply(obj,out+1,read,write)&&writes.empty());
    assert(uc_pc_control_ram(0x93fff800u,2048));
    assert(!uc_pc_control_ram(0xffffffffu,2));
    std::puts("UC_CONTROL_TEXT_TEST passed");
}
