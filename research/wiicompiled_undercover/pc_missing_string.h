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
using UcMissingPackage = std::array<char,96>;
// Same bounded control-list traversal as uc_pc_package_in_control.
// Return an empty name for malformed, unrecognized or absent strings.
template<class Read32, class Read8>
inline UcMissingPackage uc_missing_package(Read32 read32, Read8 read8) {
    auto valid=[](uint32_t a,uint32_t n){return !(a&3u) && uc_missing_ram(a,n);};
    const uint32_t eng=read32(0x8070ba10u);
    if (!valid(eng,4)) return {};
    const uint32_t engine=read32(eng);
    if (!valid(engine,228)) return {};
    uint32_t node=read32(engine+224u);
    for (unsigned i=0;node && i<128;++i) {
        if (!valid(node,36)) return {};
        if (read32(node+32u)) {
            const uint32_t name=read32(node+12u);
            UcMissingPackage result{};
            for (unsigned j=0;j<result.size();++j) {
                if (!uc_missing_ram(name,j+1)) return {};
                const auto c=read8(name+j);
                if (!c) return result;
                if (!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'||c=='.'||c=='-')) return {};
                result[j]=static_cast<char>(c);
            }
            return {};
        }
        node=read32(node+4u);
    }
    return {};
}
struct UcMissingKey {
    uint32_t guid, object, language;
    UcMissingPackage package;
    bool operator==(const UcMissingKey& b) const {
        return guid==b.guid && object==b.object && language==b.language && package==b.package;
    }
};
struct UcMissingTrace {
    std::array<UcMissingKey,32> seen{};
    unsigned count=0;
    template<class Read32, class Read16, class Package, class Report>
    void observe(uint32_t object, uint32_t output, Read32 read32, Read16 read16,
                 Package package, Report report) {
        if (count==seen.size() || (object&3u) || (output&1u) ||
            !uc_missing_ram(object,104u) || !uc_missing_ram(output,2048u) || read32(object+24u)!=2u) return;
        constexpr char missing[]="MISSING STRING";
        for (unsigned i=0;i<sizeof(missing);++i)
            if (read16(output+2*i)!=static_cast<uint16_t>(missing[i])) return;
        const UcMissingKey key{read32(object+12u),read32(object+16u),read32(object+100u),package()};
        for (unsigned i=0;i<count;++i) if (seen[i]==key) return;
        seen[count++]=key;
        report(key,count==seen.size());
    }
};
