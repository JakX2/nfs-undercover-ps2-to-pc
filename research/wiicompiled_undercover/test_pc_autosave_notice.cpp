#include "pc_control_text.h"
#include <cassert>
#include <array>
#include <string>
#include <unordered_map>
int main(int argc, char**) {
    constexpr uint32_t obj=0x81000000u,out=0x81001000u;
    constexpr uint32_t eng=0x81002000u,engine=0x81003000u,node=0x81004000u,name=0x81005000u,other=0x81006000u;
    std::unordered_map<uint32_t,uint32_t> mem{{0x8070ba10u,eng},{eng,engine},{engine+224,node},{node+32,1},{node+12,name},{node+4,0},{obj+24,2},{obj+16,0x94af4029u},{obj+100,0x6beb01e7u}};
    std::string package="Loading.fng";
    std::array<uint16_t,1024> buffer{};
    auto read32=[&](uint32_t a){return mem.at(a);};
    auto read8=[&](uint32_t a){return static_cast<uint8_t>(package.c_str()[a-name]);};
    auto active=[&]{return uc_pc_loading_in_control(read32,read8);};
    auto read16=[&](uint32_t a){return buffer.at((a-out)/2);};
    auto write16=[&](uint32_t a,uint16_t v){buffer.at((a-out)/2)=v;};
    auto run=[&]{return uc_pc_frontend_text_apply(obj,out,read32,read16,write16,active());};
    auto result=[&]{std::string s;for(auto ch:buffer){if(!ch)break;s+=char(ch);}return s;};
    auto put=[&](const std::string& s){buffer.fill(0);for(size_t i=0;i<s.size();++i)buffer.at(i)=static_cast<unsigned char>(s[i]);};
    const bool enabled=argc==2;
    assert(uc_pc_autosave_notice_enabled()==enabled);
    assert(active());
    assert(run()==enabled);
    if(enabled) assert(result()=="Need for Speed Undercover uses an Autosave feature.");
    buffer.fill(0);mem[obj+100]=0xef9bea80u;assert(run()==enabled);
    if(enabled) assert(result()=="When Autosave is enabled, game progress and settings are saved automatically. Do not close the game or switch off your computer while saving.");
    mem[obj+100]=0x159d2f37u;mem[obj+16]=0xfedb0137u;put("Accept");assert(run()==enabled);assert(result()==(enabled?"Enter":"Accept"));
    mem[obj+16]=0x0a6d8aa9u;put("Accept");assert(run()==enabled);
    put("Accept other");assert(!run());
    mem[obj+16]=0x12345678u;put("Accept");assert(!run());
    mem[obj+16]=0xfedb0137u;package="OtherScreen";assert(!active()&&!run());
    package="Loading.fng";mem[node+32]=0;assert(!active());
    mem[node+4]=other;mem[other+32]=1;mem[other+12]=name;assert(active());
    mem[other+32]=0;mem[other+4]=node;assert(!active()); // bounded cycle
    mem[node+32]=1;mem[node+12]=0x817fffffu;assert(!active());mem[node+12]=name;
    mem[0x8070ba10u]=0;assert(!active());mem[0x8070ba10u]=eng;
    mem[engine+224]=0xdeadbeefu;assert(!active());mem[engine+224]=node;
    mem[obj+24]=1;mem[obj+16]=0x473b65e5u;assert(uc_pc_intro_image_candidate(obj,read32));
    mem[obj+16]=0x072ae3c9u;assert(uc_pc_intro_image_candidate(obj,read32));
    mem[obj+24]=2;assert(!uc_pc_intro_image_candidate(obj,read32));
    mem[obj+24]=1;mem[obj+16]=0x12345678u;assert(!uc_pc_intro_image_candidate(obj,read32));
    assert(!uc_pc_intro_image_candidate(0x817ffffcu,read32));
    assert(!uc_pc_intro_image_candidate(obj+1,read32));
    std::puts("UC_AUTOSAVE_NOTICE_TEST passed");
}
