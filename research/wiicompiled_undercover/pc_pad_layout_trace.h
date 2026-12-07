#pragma once
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "pc_control_text.h"

inline bool uc_pad_layout_trace_enabled() {
    static const bool enabled=[] {
        const char* v=std::getenv("UC_PC_PAD_LAYOUT_TRACE");
        return v && !std::strcmp(v,"1") && uc_pc_pad_frontend(std::getenv("UC_PC_CONTROL_DEVICE"));
    }();
    return enabled;
}
struct UcPadLayoutKey {
    uint32_t guid,hash,type,language;
    bool operator==(const UcPadLayoutKey& b) const {
        return guid==b.guid && hash==b.hash && type==b.type && language==b.language;
    }
};
struct UcPadLayoutTrace {
    std::array<UcPadLayoutKey,512> seen{};
    unsigned count=0;
    template<class R32,class R8,class Report>
    void observe(uint32_t obj,R32 r32,R8 r8,Report report) {
        if(count==seen.size() || (obj&3u) || !uc_pc_control_ram(obj,28u)) return;
        if(!uc_pc_package_in_control(r32,r8,"FeControllerConfig_Rev.fng")) return;
        const auto type=r32(obj+24u);
        if(type!=1u && type!=2u && type!=5u) return;
        if(type==2u && !uc_pc_control_ram(obj,104u)) return;
        const UcPadLayoutKey key{r32(obj+12u),r32(obj+16u),type,type==2u?r32(obj+100u):0u};
        for(unsigned i=0;i<count;++i) if(seen[i]==key) return;
        seen[count++]=key;
        report(key,count==seen.size());
    }
};
