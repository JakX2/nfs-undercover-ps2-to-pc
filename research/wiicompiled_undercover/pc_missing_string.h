#pragma once
#include <array>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cstdio>

// Diagnostic only. No changes to guest strings or frontend object state.
inline bool uc_missing_trace_enabled() {
    static const bool enabled = [] {
        const char* v = std::getenv("UC_PC_MISSING_STRING_TRACE");
        return v && std::strcmp(v,"1")==0;
    }();
    return enabled;
}
inline bool uc_missing_ram(uint32_t addr, uint32_t size) {
    return (addr >= 0x80000000u && addr < 0x81800000u && size <= 0x81800000u-addr) ||
           (addr >= 0x90000000u && addr < 0x94000000u && size <= 0x94000000u-addr);
}
struct UcMissingKey {
    uint32_t guid, object, language;
    bool main_menu;
    bool operator==(const UcMissingKey& b) const {
        return guid==b.guid && object==b.object && language==b.language && main_menu==b.main_menu;
    }
};
struct UcMissingTrace {
    std::array<UcMissingKey,32> seen{};
    unsigned count=0;
    template<class Read32, class Read16, class MainMenu, class Report>
    void observe(uint32_t object, uint32_t output, Read32 read32, Read16 read16,
                 MainMenu main_menu, Report report) {
        if (count==seen.size() || (object&3u) || (output&1u) ||
            !uc_missing_ram(object,104u) || !uc_missing_ram(output,2048u) || read32(object+24u)!=2u) return;
        constexpr char missing[]="MISSING STRING";
        for (unsigned i=0;i<sizeof(missing);++i)
            if (read16(output+2*i)!=static_cast<uint16_t>(missing[i])) return;
        const UcMissingKey key{read32(object+12u),read32(object+16u),read32(object+100u),main_menu()};
        for (unsigned i=0;i<count;++i) if (seen[i]==key) return;
        seen[count++]=key;
        report(key,count==seen.size());
    }
};
