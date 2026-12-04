#include "pc_control_text.h"
#include <cassert>
#include <array>
#include <unordered_map>
#include <string>
int main() {
    constexpr uint32_t obj=0x81000000u,out=0x81001000u;
    std::unordered_map<uint32_t,uint32_t> fields{{obj+24,2},{obj+100,0x5dd496d8u}};
    std::array<uint16_t,1024> buffer{};
    auto read32=[&](uint32_t a){return fields.at(a);};
    auto read16=[&](uint32_t a){return buffer.at((a-out)/2);};
    auto write16=[&](uint32_t a,uint16_t v){buffer.at((a-out)/2)=v;};
    auto put=[&](const std::string& s){buffer.fill(0);for(size_t i=0;i<s.size();++i)buffer.at(i)=static_cast<unsigned char>(s[i]);};
    auto get=[&]{std::string s;for(auto c:buffer){if(!c)break;s+=char(c);}return s;};
    auto run=[&]{return uc_pc_frontend_text_apply(obj,out,read32,read16,write16);};
    put("Press the A Button to continue");assert(run()&&get()=="Press Enter to Continue");
    put("Press the A Button to continue");fields[obj+100]=0;assert(!run()&&get()=="Press the A Button to continue");
    fields[obj+100]=0x5dd496d8u;put("Press the A Button on the second player's controller.");assert(!run());
    put("Loading. Please do not touch the Power Button or RESET.");assert(run()&&get()=="Loading. Please do not reset or switch off your computer.");
    put("Saving. Please do not touch the Power Button or RESET.");assert(!run());
    put("Licensed by");assert(!run());
    put("Press the A Button to continue!");assert(!run());
    put("Press the A Button to continue");fields[obj+24]=1;assert(!run());
    fields[obj+24]=2;assert(!uc_pc_frontend_text_apply(obj,0x817ffffeu,read32,read16,write16));
    assert(!uc_pc_frontend_text_apply(obj+1,out,read32,read16,write16));
    buffer.fill('A');assert(!run());
    std::puts("UC_FRONTEND_TEXT_TEST passed");
}
