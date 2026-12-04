#include "pc_control_text.h"
#include <cassert>
#include <array>
#include <string>
int main(int argc, char**) {
    constexpr uint32_t obj=0x81000000u,out=0x81001000u;
    uint32_t hash=0x6beb01e7u,type=2;
    std::array<uint16_t,1024> buffer{};
    auto read32=[&](uint32_t a){assert(a==obj+24||a==obj+100);return a==obj+24?type:hash;};
    auto read16=[&](uint32_t a){return buffer.at((a-out)/2);};
    auto write16=[&](uint32_t a,uint16_t v){buffer.at((a-out)/2)=v;};
    auto run=[&]{return uc_pc_frontend_text_apply(obj,out,read32,read16,write16);};
    auto result=[&]{std::string s;for(auto ch:buffer){if(!ch)break;s+=char(ch);}return s;};
    const bool enabled=argc==2;
    assert(uc_pc_autosave_notice_enabled()==enabled);
    assert(run()==enabled);
    if(enabled) assert(result()=="Need for Speed Undercover uses an Autosave feature.");
    buffer.fill(0);hash=0xef9bea80u;assert(run()==enabled);
    if(enabled) assert(result()=="When Autosave is enabled, game progress and settings are saved automatically. Do not close the game or switch off your computer while saving. Press Tab to continue.");
    buffer.fill(0);hash=0xef9bea81u;assert(!run()&&result().empty());
    hash=0xef9bea80u;type=1;assert(!run());type=2;
    assert(!uc_pc_frontend_text_apply(obj,0x817ffffeu,read32,read16,write16));
    assert(!uc_pc_frontend_text_apply(obj+1,out,read32,read16,write16));
    std::puts("UC_AUTOSAVE_NOTICE_TEST passed");
}
