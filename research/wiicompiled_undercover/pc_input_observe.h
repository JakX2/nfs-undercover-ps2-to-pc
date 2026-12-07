#pragma once
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>

// RX9E69 read-only input observation. Never changes the selected profile.
inline bool uc_input_word_address(uint32_t a) {
    return !(a&3u) && ((a>=0x80000000u && a<=0x817ffffcu) ||
                       (a>=0x90000000u && a<=0x93fffffcu));
}
struct UcInputSample {
    uint32_t sim=0xffffffffu, inhibit=0xffffffffu, device=0xffffffffu;
    std::array<char,96> package{};
    bool operator==(const UcInputSample& b) const {
        return sim==b.sim && inhibit==b.inhibit && device==b.device && package==b.package;
    }
};
template<class R32,class R8>
UcInputSample uc_input_sample(uint32_t sda,uint32_t status,R32 r32,R8 r8) {
    UcInputSample out;
    const uint32_t slot=sda-0x2460u, inhibit=sda-0x2420u;
    if (uc_input_word_address(slot)) {
        const uint32_t ptr=r32(slot);
        if (!ptr) out.sim=0;
        else if (ptr<=0xffffffd7u && uc_input_word_address(ptr) && uc_input_word_address(ptr+0x28u)) out.sim=r32(ptr+0x28u);
    }
    if (uc_input_word_address(inhibit)) out.inhibit=r32(inhibit);
    if (status<=0xffffffa3u && uc_input_word_address(status) && uc_input_word_address(status+0x5cu)) out.device=r8(status+0x5cu);
    return out;
}
struct UcInputChanges {
    UcInputSample last{};
    unsigned count=0;
    bool observe(const UcInputSample& s) {
        if (count>=256 || (count && last==s)) return false;
        last=s; ++count; return true;
    }
};
inline void uc_input_observe(const UcInputSample& s) {
    static thread_local UcInputChanges changes;
    if (changes.observe(s)) std::fprintf(stderr,"UC_INPUT_CONTEXT sim=%u inhibit=%08X dev=%u package=%s\n",unsigned(s.sim),unsigned(s.inhibit),unsigned(s.device),s.package[0]?s.package.data():"(none)");
}
struct UcInputPromptKey {
    uint32_t fn,category,action,port,result;
    bool operator==(const UcInputPromptKey& b) const {
        return fn==b.fn && category==b.category && action==b.action && port==b.port && result==b.result;
    }
};
struct UcInputPromptHistory {
    std::array<UcInputPromptKey,512> seen{};
    unsigned count=0;
    bool observe(const UcInputPromptKey& k) {
        if (count==seen.size()) return false;
        for (unsigned i=0;i<count;++i) if (seen[i]==k) return false;
        seen[count++]=k; return true;
    }
};
struct UcInputPromptScope {
    bool enabled;
    uint32_t fn,category,action,port;
    const uint32_t& result;
    ~UcInputPromptScope() {
        if (!enabled) return;
        static thread_local UcInputPromptHistory history;
        const UcInputPromptKey k{fn,category,action,port,result};
        if (history.observe(k)) std::fprintf(stderr,"UC_INPUT_PROMPT fn=%08X category=%u action=%08X port=%u result=%08X\n",unsigned(fn),unsigned(category),unsigned(action),unsigned(port),unsigned(result));
    }
};
