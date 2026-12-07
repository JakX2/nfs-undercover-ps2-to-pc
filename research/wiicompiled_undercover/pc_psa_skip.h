#pragma once
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <string_view>
inline bool uc_psa_profile(const char* device,const char* override_value) {
    if (!device || (override_value && std::strcmp(override_value,"1")!=0)) return false;
    const std::string_view d(device);
    return d=="keyboard" || d=="xbox" || d=="ps4";
}
inline bool uc_psa_enabled() {
    return uc_psa_profile(std::getenv("UC_PC_CONTROL_DEVICE"),std::getenv("UC_PC_SKIP_PSA"));
}
struct UcPsaOnce {
    bool attempted=false;
    bool take(bool enabled,uint32_t state,bool package_matches) {
        if (attempted || !enabled || state!=15u || !package_matches) return false;
        attempted=true;
        return true;
    }
};
