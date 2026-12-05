#include "pc_missing_string.h"
#include <cassert>
#include <string>
int main() {
    constexpr uint32_t obj=0x81000000u, out=0x81001000u;
    std::string rendered="MISSING STRING";
    uint32_t type=2, guid=7, hash=8, lang=9;
    bool menu=true;
    unsigned reports=0, reads=0;
    UcMissingTrace trace;
    auto r32=[&](uint32_t a) {
        ++reads;
        switch(a-obj) {case 12:return guid;case 16:return hash;case 24:return type;case 100:return lang;default:assert(false);return 0u;}
    };
    auto r16=[&](uint32_t a) {++reads;assert(a>=out && (a-out)%2==0);return uint16_t(rendered.c_str()[(a-out)/2]);};
    auto context=[&]{UcMissingPackage p{};std::strcpy(p.data(),menu?"FeMainMenu.fng":"FeMainMenu_Sub.fng");return p;};
    auto report=[&](UcMissingKey k,bool full){++reports;assert(k.guid==guid && k.object==hash && k.language==lang && k.package==context());assert(full==(reports==32));};
    auto run=[&]{trace.observe(obj,out,r32,r16,context,report);};
    for (auto bad:{"","MISSING STRING!","Missing String","MISSING STRIN","Song: valid"}) {rendered=bad;run();assert(!reports);}
    rendered="MISSING STRING";type=1;run();assert(!reports);type=2;
    auto before=reads;
    for (auto a:{0u,obj+1,0x817fffdcu,0xffffffffu}) trace.observe(a,out,r32,r16,context,report);
    for (auto a:{0u,out+1,0x817ffffeu,0xffffffffu}) trace.observe(obj,a,r32,r16,context,report);
    assert(reads==before && !reports);
    for(unsigned i=0;i<100;++i)run();
    assert(reports==1);
    menu=false;run();assert(reports==2);
    ++guid;run();assert(reports==3);
    ++hash;run();assert(reports==4);
    while(reports<32){++lang;run();}
    before=reads;++lang;run();assert(reports==32 && reads==before);
    assert(uc_missing_ram(0x90000000u,2048u) && !uc_missing_ram(0x93ffffffu,2u));
    std::puts("UC_MISSING_STRING_TEST exact text, guards, deduplication and saturation passed");
}
